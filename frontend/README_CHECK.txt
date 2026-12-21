ThermalWatch UI redesign package

Validated:
- package.json is valid JSON.
- src/App.jsx and src/main.jsx parse successfully as JSX.
- ScanEye is exported by the included lucide-react dependency version.
- The active entry point imports only App.jsx and index.css; the zero-byte placeholder component/page files were unused and have been removed from this cleaned package.

On Windows, from this frontend folder run:
  npm install
  npm run dev

Do not copy node_modules from another operating system. The production build could not be executed in this Linux validation environment because the uploaded Windows node_modules archive does not contain the Linux Rollup optional binary. npm install on Windows will install the correct platform dependencies.
