# splitter

Small Node CLI that splits shared expenses. ES modules, Node built-ins only, no npm dependencies. Tests use `node:test` (`npm test`).

## vstack

### Commands
| check | command |
|---|---|
| test | `npm test` |

### Standards
- Node built-ins only. No dependencies.
- Money is integer cents everywhere. Never do float math on money.
- Pure logic in `src/` modules; `src/cli.js` only parses args, does I/O and formats output.

### Leave alone
- `package.json` scripts.
