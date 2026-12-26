import { Controller } from "@hotwired/stimulus";

// Highlights code blocks. The library is only loaded on pages that have any.
export default class extends Controller {
  async connect() {
    const blocks = this.element.querySelectorAll("pre code");
    if (!blocks.length) return;

    const [{ default: hljs }] = await Promise.all([
      import("highlight.js/lib/common"),
      import("highlight.js/styles/monokai-sublime.css"),
    ]);
    blocks.forEach((block) => hljs.highlightElement(block));
  }
}
