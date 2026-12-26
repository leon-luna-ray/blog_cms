import "swiper/css/bundle";
import "../styles/index.scss";

import { Application } from "@hotwired/stimulus";
import Carousel from "@stimulus-components/carousel";

import CommentController from "../controllers/comment_controller";
import HighlightController from "../controllers/highlight_controller";
import NavbarController from "../controllers/navbar_controller";

window.Stimulus = Application.start();
window.Stimulus.register("carousel", Carousel);
window.Stimulus.register("comment", CommentController);
window.Stimulus.register("highlight", HighlightController);
window.Stimulus.register("navbar", NavbarController);
