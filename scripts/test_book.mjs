import test from "node:test";
import assert from "node:assert/strict";
import {compileBook} from "./book-core.mjs";
const book={title:"試験 <script>",chapters:[{id:"one",number:1,title:"基礎",status:"draft"},{id:"two",number:2,title:"次",status:"planned"}]};
const diagram='\n\n```diagram\n{"kind":"flow","caption":"関係","items":[{"title":"A","text":"a"},{"title":"B","text":"b"}]}\n```';
test("static HTML, escaping, chapter links and numbered figure",()=>{const h=compileBook(book,{one:"## 節\n\n**重要** <script>bad</script>"+diagram},"");assert.match(h,/図 1\.1/);assert.match(h,/<strong>重要<\/strong>/);assert.match(h,/未執筆/);assert.match(h,/href="#one"/);assert.doesNotMatch(h,/<script>/);assert.doesNotMatch(h,/id="two"/)});
test("reject missing manuscript, duplicate ID, unknown diagram",()=>{assert.throws(()=>compileBook(book,{},""));assert.throws(()=>compileBook({...book,chapters:[book.chapters[0],book.chapters[0]]},{one:"x"},""));assert.throws(()=>compileBook(book,{one:diagram.replace("flow","unknown")},""))});
test("tables and questions",()=>{const h=compileBook(book,{one:"| a | b |\n|---|---|\n| x | y |\n\n1. question\n2. answer"},"");assert.match(h,/<table>/);assert.match(h,/<ol><li>question<\/li><li>answer/);});
