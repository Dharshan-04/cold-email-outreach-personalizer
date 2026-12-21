import fs from "node:fs";
import path from "node:path";
import ts from "typescript";

function checkFile(file, errors) {
  const source = ts.createSourceFile(file, fs.readFileSync(file, "utf8"), ts.ScriptTarget.Latest, true);
  function visit(node) {
    if (ts.isFunctionDeclaration(node) || ts.isArrowFunction(node) || ts.isMethodDeclaration(node) || ts.isFunctionExpression(node)) {
      const start = source.getLineAndCharacterOfPosition(node.getStart(source)).line;
      const end = source.getLineAndCharacterOfPosition(node.end).line;
      if (end - start + 1 > 60) errors.push(`${file}:${start + 1} (${end - start + 1} lines)`);
    }
    ts.forEachChild(node, visit);
  }
  visit(source);
}

function walk(directory, errors) {
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    const file = path.join(directory, entry.name);
    if (entry.isDirectory()) walk(file, errors);
    else if (/\.tsx?$/.test(file)) checkFile(file, errors);
  }
}

const errors = [];
for (const directory of ["app", "lib", "tests"]) walk(directory, errors);
console.log(errors.length ? errors.join("\n") : "TypeScript function lengths OK.");
process.exitCode = errors.length ? 1 : 0;
