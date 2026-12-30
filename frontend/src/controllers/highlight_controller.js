import { Controller } from "@hotwired/stimulus";

// Highlights code blocks and adds a copy button. The library is only loaded on
// pages with code in a named language.
export default class extends Controller {
  async connect() {
    const blocks = this.element.querySelectorAll("pre code");
    if (!blocks.length) return;

    blocks.forEach((block) => this.addCopyButton(block));

    // Without a language the library guesses, often wrongly
    const named = this.element.querySelectorAll('pre code[class*="language-"]');
    if (!named.length) return;
    const { default: hljs } = await import("highlight.js/lib/common");
    named.forEach((block) => hljs.highlightElement(block));
  }

  addCopyButton(block) {
    const pre = block.closest("pre");
    if (pre.parentElement.classList.contains("code-block")) return;

    const wrapper = document.createElement("div");
    wrapper.className = "code-block";
    pre.replaceWith(wrapper);
    // Long lines scroll, so the block has to be reachable by keyboard
    pre.tabIndex = 0;

    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn";
    button.textContent = "Copy";
    button.addEventListener("click", async () => {
      await navigator.clipboard.writeText(block.textContent.trimEnd());
      button.textContent = "Copied";
      setTimeout(() => (button.textContent = "Copy"), 2000);
    });
    wrapper.append(pre, button);
  }
}
