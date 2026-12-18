import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const imageUrl = process.argv[2];
if (!/^https:\/\/raw\.githubusercontent\.com\/[\w.-]+\/[\w.-]+\/preview-images\/fanpage-[a-f0-9]{20}\.png$/.test(imageUrl ?? "")) {
  throw new Error("URL PNG công khai không hợp lệ.");
}
const html = readFileSync("index.html", "utf8");
const marker = "<!-- FACEBOOK_PREVIEW -->";
if (html.split(marker).length !== 2) throw new Error("Thiếu vị trí chèn Open Graph duy nhất trong index.html.");
const metadata = [
  '<meta property="og:image" content="' + imageUrl + '">',
  '<meta property="og:image:type" content="image/png">',
  '<meta property="og:image:width" content="1200">',
  '<meta property="og:image:height" content="630">',
  '<meta property="og:image:alt" content="Bản xem trước danh mục Fanpage của TONGKHOPAGE.COM">',
].join("\n  ");
mkdirSync("dist", { recursive: true });
writeFileSync("dist/index.html", html.replace(marker, metadata));

if (html.includes("/* insightLinks data:begin */")) {
  execFileSync("python3", ["sync-fanpage.py", "dist/index.html"], { stdio: "inherit" });
}
