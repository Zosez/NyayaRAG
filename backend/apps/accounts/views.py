from django.conf import settings
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import LoginSerializer, ProfileSerializer, RegisterSerializer

COOKIE = "nyaya_refresh"
PATH = "/api/v1/auth/"


def revoke(request):
    try:
        RefreshToken(request.COOKIES.get(COOKIE, "")).blacklist()
    except TokenError:
        pass


def signed_in(request, user, remember=False, status=200):
    revoke(request)
    token = RefreshToken.for_user(user)
    response = Response(
        {"access": str(token.access_token), "user": ProfileSerializer(user).data},
        status=status,
    )
    response.set_cookie(
        COOKIE,
        str(token),
        path=PATH,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        max_age=int(token.lifetime.total_seconds()) if remember else None,
    )
    return response


class SessionView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get_authenticate_header(self, request):
        return "Bearer"

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.method == "POST":
            origin = request.headers.get("Origin")
            if request.headers.get("X-Nyaya-Client") != "web" or (
                origin
                and origin not in settings.CORS_ALLOWED_ORIGINS
                and origin != request.build_absolute_uri("/").rstrip("/")
            ):
                raise PermissionDenied()


class Register(SessionView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return signed_in(request, serializer.save(), status=201)


class Login(SessionView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        return signed_in(request, data["user"], data["rememberMe"])


class Refresh(SessionView):
    def post(self, request):
        raw = request.COOKIES.get(COOKIE)
        if raw:
            try:
                token = RefreshToken(raw)
                JWTAuthentication().get_user(token)
                return Response({"access": str(token.access_token)})
            except TokenError:
                pass
        return Response({"detail": "Session expired."}, status=401)


class Logout(SessionView):
    def post(self, request):
        revoke(request)
        response = Response(status=204)
        response.delete_cookie(COOKIE, path=PATH, samesite="Lax")
        return response


class Me(APIView):
    def get(self, request):
        return Response(ProfileSerializer(request.user).data)
