from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path

from ingestion.extract import differences, missing_numbers

from .models import LegalPage
from .review import evidence, record


class ReviewFlag(admin.SimpleListFilter):
    title = "Review flag"
    parameter_name = "flag"

    def lookups(self, request, model_admin):
        return (
            ("glyphs", "Unusual glyphs"),
            ("numbers", "PDF numbers missing in OCR"),
            ("symbols", "Check symbols"),
            ("mixed", "Mixed numerals"),
            ("empty", "Missing candidate"),
        )

    def queryset(self, request, queryset):
        label = dict(self.lookup_choices).get(self.value())
        if self.value() == "glyphs":
            return queryset.filter(correction__isnull=False).exclude(
                correction__warnings={}
            )
        return queryset.filter(flags__icontains=label) if label else queryset


@admin.register(LegalPage)
class LegalPageAdmin(admin.ModelAdmin):
    list_display = ("edition", "number", "status", "revision", "warnings")
    list_filter = (ReviewFlag, "edition", "status", "edition__current")
    list_display_links = ("edition", "number")
    list_select_related = ("edition",)
    search_fields = ("edition__filename", "=number")
    list_per_page = 40
    actions = None

    def warnings(self, page):
        return ", ".join(page.flags)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_urls(self):
        return [
            path(
                "<int:pk>/image/",
                self.admin_site.admin_view(self.image),
                name="legislation_page_image",
            ),
            *super().get_urls(),
        ]

    def image(self, request, pk):
        page = get_object_or_404(LegalPage.objects.select_related("edition"), pk=pk)
        if not self.has_view_permission(request, page):
            raise PermissionDenied
        try:
            return HttpResponse(evidence(page), content_type="image/png")
        except ValidationError as exc:
            raise Http404 from exc

    def change_view(self, request, object_id, form_url="", extra_context=None):
        page = self.get_object(request, object_id)
        if page is None:
            raise Http404
        if not self.has_view_permission(request, page):
            raise PermissionDenied
        text = page.draft
        revision = str(page.revision)
        if request.method == "POST":
            if not self.has_change_permission(request, page):
                raise PermissionDenied
            text = request.POST.get("draft", "").replace("\r\n", "\n")
            revision = request.POST.get("revision", "")
            try:
                record(
                    page.pk,
                    request.user,
                    revision,
                    request.POST.get("action"),
                    text,
                    request.POST.get("confirm") == "yes",
                )
            except ValidationError as exc:
                self.message_user(request, exc.messages[0], messages.ERROR)
            else:
                self.message_user(request, "Review revision saved.")
                return redirect(request.path)
        siblings = page.edition.pages
        return TemplateResponse(
            request,
            "admin/legislation/review.html",
            {
                **self.admin_site.each_context(request),
                "title": str(page),
                "page": page,
                "draft": text,
                "revision": revision,
                "opts": self.opts,
                "previous": siblings.filter(number=page.number - 1).first(),
                "following": siblings.filter(number=page.number + 1).first(),
                "missing": missing_numbers(page.original, page.ocr),
                "changes": differences(page.original, page.ocr),
                "reviews": page.reviews.select_related("reviewer").order_by(
                    "-revision"
                ),
                "editable": self.has_change_permission(request, page)
                and page.edition.current,
            },
        )
