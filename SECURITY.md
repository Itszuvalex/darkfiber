# Security

Darkfiber is a colorscheme: Lua that sets highlight groups, plus static palette
files and a static site. It has no runtime dependencies, no install scripts, no
package-registry releases and no CI secrets.

## Reporting a vulnerability

Use GitHub's private reporting:
[Report a vulnerability](https://github.com/Itszuvalex/darkfiber/security/advisories/new).
Please don't open a public issue for it.

## How the repository is protected

- `main` can't be force-pushed or deleted, and history stays linear.
- No branch other than `main` can be created in this repository; changes come
  in from forks as pull requests.
- Tags can't be moved or deleted once pushed, so a pinned tag always means the
  same code.
- GitHub Actions may only run GitHub-owned actions; the workflow token is
  read-only and can't approve pull requests. Workflows from first-time and
  external contributors need approval before they run.
- Secret scanning with push protection is on.
- The site sends a Content-Security-Policy that allows only its own hashed
  script and loads nothing from other origins except Google Fonts.

## Using Darkfiber safely

Plugin managers run a plugin's Lua when Neovim starts, so pin Darkfiber to a
commit or tag you have read rather than following `main`. With lazy.nvim:

```lua
{ 'Itszuvalex/darkfiber', commit = '<sha>' }
```

and commit your `lazy-lock.json`.
