import "./fonts.css";
import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

// the explorer's code is its own chunk, fetched with the data, so the first screen does not wait for it
async function render(data: StudyData): Promise<void> {
  if (!Array.isArray(data.cells) || data.cells.length !== 400 || typeof data.groups !== "object") throw new Error("unexpected data shape");
  const { mountRecords } = await import("./records");
  mountRecords(app, data);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading the 400 seed records";
  errorBox.hidden = true;
  try {
    const [data] = await Promise.all([loadData(), import("./records")]);
    await render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());

// Fetch data.json when the records near the screen, when the hero entrance ends (is-entered) or 2.5 s after load,
// whichever is first, so it is never requested while the first screen paints.
function whenNeeded(run: () => void): void {
  let done = false;
  const go = () => { if (!done) { done = true; io?.disconnect(); mo?.disconnect(); run(); } };
  const io = "IntersectionObserver" in window
    ? new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) go(); }, { rootMargin: "100% 0px" })
    : null;
  io?.observe(document.querySelector("#records")!);
  const hero = document.querySelector(".hero");
  const entered = () => !hero || hero.classList.contains("is-entered");
  const mo = hero && "MutationObserver" in window
    ? new MutationObserver(() => { if (entered()) window.setTimeout(go, 200); })
    : null;
  if (hero) mo?.observe(hero, { attributes: true, attributeFilter: ["class"] });
  const later = () => { if (entered()) window.setTimeout(go, 200); window.setTimeout(go, 2500); };
  if (document.readyState === "complete") later();
  else window.addEventListener("load", later, { once: true });
}
whenNeeded(() => void start());
