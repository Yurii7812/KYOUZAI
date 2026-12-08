import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {compileBook} from "./book-core.mjs";
const args=process.argv.slice(2);
if(args.length!==3||args[1]!=="-o"){console.error("Usage: node scripts/book.mjs book.json -o index.html");process.exit(2)}
const manifestPath=path.resolve(args[0]),base=path.dirname(manifestPath);
const book=JSON.parse(fs.readFileSync(manifestPath,"utf8"));
const chapters=Object.create(null);
for(const c of book.chapters){
 if(c.status==="planned")continue;
 if(typeof c.file!=="string"||path.isAbsolute(c.file))throw Error("Invalid chapter path");
 const src=fs.realpathSync(path.resolve(base,c.file));
 if(!src.startsWith(fs.realpathSync(base)+path.sep))throw Error("Chapter outside book directory");
 chapters[c.id]=fs.readFileSync(src,"utf8");
}
const css=fs.readFileSync(fileURLToPath(new URL("../assets/book.css",import.meta.url)),"utf8");
const html=compileBook(book,chapters,css);
fs.mkdirSync(path.dirname(path.resolve(args[2])),{recursive:true});fs.writeFileSync(args[2],html);
console.log("Built "+args[2]);
