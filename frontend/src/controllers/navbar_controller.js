import { Controller } from "@hotwired/stimulus";

const ONE_YEAR = 60 * 60 * 24 * 365;

export default class extends Controller {
  toggleTheme() {
    const isDark = document.documentElement.classList.toggle("dark");
    // Read by base.html, so that the server renders the right theme
    document.cookie = `theme=${isDark ? "dark" : "light"}; path=/; max-age=${ONE_YEAR}; samesite=lax`;
  }
}
