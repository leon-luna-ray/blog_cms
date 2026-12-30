import { Controller } from "@hotwired/stimulus";
import Tribute from "tributejs";

// Suggests @mentions and :emoji: while writing a comment
export default class extends Controller {
  static values = { mentionUrl: String, emojiUrl: String };

  connect() {
    this.textarea = this.element.querySelector("textarea[name=comment]");
    this.tribute = new Tribute({
      collection: [
        {
          trigger: "@",
          values: this.lazy(async () => {
            const { result } = await this.fetchJson(this.mentionUrlValue);
            return result.map((name) => ({ key: name, value: name }));
          }),
        },
        {
          trigger: ":",
          menuShowMinLength: 1,
          menuItemLimit: 5,
          values: this.lazy(async () =>
            Object.entries(await this.fetchJson(this.emojiUrlValue)).map(
              ([key, value]) => ({ key, value })
            )
          ),
          menuItemTemplate: ({ original }) =>
            `${original.value} <small>:${original.key}:</small>`,
          selectTemplate: ({ original }) => `:${original.key}:`,
        },
      ],
    });
    this.tribute.attach(this.textarea);
  }

  disconnect() {
    this.tribute.detach(this.textarea);
  }

  // Load the suggestions once, the first time that they are needed
  lazy(load) {
    let promise;
    return (_text, callback) => {
      promise = promise || load();
      promise.then(callback, (error) => {
        promise = undefined;
        console.error(error);
        callback([]);
      });
    };
  }

  async fetchJson(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`${url}: ${response.status}`);
    return response.json();
  }
}
