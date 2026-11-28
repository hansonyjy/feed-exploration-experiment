import "@fontsource/archivo/400.css";
import "@fontsource/archivo/500.css";
import "@fontsource/archivo/600.css";
import "@fontsource/archivo/700.css";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "./palettes.css";
import "./style.css";
import "./redesign.css";
import { renderStory, scrollToHash } from "./redesign";

const main = document.getElementById("main")!;
const navHost = document.getElementById("nav-host")!;
void renderStory(main, navHost);
window.addEventListener("hashchange", scrollToHash);
