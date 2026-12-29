import { laws } from "./laws";

export const question = "What are the legal requirements for registering a private company in Nepal?";
export const intro = "Company registration in Nepal is governed by relevant provisions of the Companies Act, 2063. The applicable requirements depend on the type of company and the provisions currently in force.";
export const note = "These are research starting points, not a complete statutory checklist. Verify the original provisions and current requirements before acting.";
export const references = [
    { title: "Choose the company structure",
      detail: "Identify the proposed company form and confirm which registration provisions apply.",
      topic: "Relevant company formation provision",
      excerpt: "Retrieved statutory text will appear here. Open the original Act to check the applicable wording." },
    { title: "Prepare incorporation documents",
      detail: "Review the documents and particulars required by the registering authority.",
      topic: "Incorporation documentation",
      excerpt: "This source area will show the verified legal passage returned by the retrieval system." },
    { title: "Complete registration formalities",
      detail: "Submit the relevant application and verify applicable approvals and subsequent obligations.",
      topic: "Registration procedures",
      excerpt: "The original Nepali or English statutory text can be inspected here when retrieved." },
];

export const messages = {
    searching: "Searching legal sources...",
    preparing: "Preparing your response...",
    empty: "No sufficiently relevant legal provisions were found in the supported documents. Try rephrasing your question or selecting another law.",
    unsupported: "This question may fall outside the legislation currently supported by Legal RAG.",
    error: "We couldn't complete your request. Please try again.",
    offline: "Live research is not connected yet. Only the company registration example is available.",
};

export type Status = keyof typeof messages | "example";

export function preview(text: string, law: string): Status {
    if ([question, "How can I register a private company in Nepal?"].includes(text)) {
        return law === "all" || law === laws[0].slug ? "example" : "empty";
    }
    if (/\b(divorce|custody|criminal law)\b/i.test(text)) return "unsupported";
    return "offline";
}
