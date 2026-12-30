import "@fontsource-variable/schibsted-grotesk";
import "@fontsource/sometype-mono/latin-400.css";
import "@fontsource/sometype-mono/latin-700.css";
import "@fontsource/kalam/latin-400.css";
import "swiper/css/bundle";
import "../styles/index.css";

import { Application } from "@hotwired/stimulus";

import CarouselController from "../controllers/carousel_controller";
import CommentController from "../controllers/comment_controller";
import HighlightController from "../controllers/highlight_controller";
import NavbarController from "../controllers/navbar_controller";

window.Stimulus = Application.start();
window.Stimulus.register("carousel", CarouselController);
window.Stimulus.register("comment", CommentController);
window.Stimulus.register("highlight", HighlightController);
window.Stimulus.register("navbar", NavbarController);
