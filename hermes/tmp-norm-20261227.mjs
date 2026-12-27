import { readFileSync, writeFileSync, readdirSync } from "node:fs";

const dir = "drafts/2026-12-27/";

const NAMES = [
  ["bbc.co.uk", "BBC News"],
  ["elespanol.com", "El Español"],
  ["europapress.es", "Europa Press"],
  ["elcorreogallego.es", "El Correo Gallego"],
  ["eldiario.es", "elDiario.es"],
  ["20minutos.es", "20minutos"],
  ["elmundo.es", "El Mundo"],
  ["lavanguardia.com", "La Vanguardia"],
  ["elprogreso.es", "El Progreso"],
  ["cope.es", "COPE Lugo"],
  ["laregion.es", "La Región"],
  ["abc.es", "ABC"],
  ["yahoo.com", "Yahoo News"],
  ["aol.com", "AOL News"],
  ["stepsecurity.io", "StepSecurity"],
  ["johnjean.io", "John Jean — security advisory"],
  ["news.ycombinator.com", "Hacker News"],
  ["theverge.com", "The Verge"],
  ["investors.metals.co", "The Metals Company"],
  ["isa.org.jm", "International Seabed Authority"],
  ["wired.com", "Wired"],
  ["bleepingcomputer.com", "BleepingComputer"],
  ["support.apple.com", "Apple Support"],
  ["techcrunch.com", "TechCrunch"],
  ["wsj.com", "The Wall Street Journal"],
  ["culturedcode.com", "Cultured Code"],
  ["hms.harvard.edu", "Harvard Medical School"],
  ["healthcarenewscenter.com", "Healthcare News Center"],
  ["epoch.ai", "Epoch AI"],
  ["courtlistener.com", "CourtListener — court filing"],
  ["9to5google.com", "9to5Google"],
  ["workspaceupdates.googleblog.com", "Google Workspace Updates"],
];

const nameFor = (url) => {
  const hit = NAMES.find(([d]) => url.includes(d));
  return hit ? hit[1] : new URL(url).hostname;
};

let converted = 0;
for (const f of readdirSync(dir)) {
  const p = dir + f;
  const j = JSON.parse(readFileSync(p, "utf8"));
  let touched = false;
  for (const a of j.articles) {
    if (!Array.isArray(a.sources)) continue;
    a.sources = a.sources.map((s) => {
      if (typeof s === "string") {
        touched = true;
        converted += 1;
        return { name: nameFor(s), url: s };
      }
      return s;
    });
  }
  if (touched) writeFileSync(p, JSON.stringify(j, null, 2) + "\n");
}
console.log(`converted ${converted} article source strings to objects`);
