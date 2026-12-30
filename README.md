# Coffee&Code

[![Deploy to Railway](https://github.com/leon-luna-ray/blog_cms/actions/workflows/deploy.yml/badge.svg?branch=main)](https://github.com/leon-luna-ray/blog_cms/actions/workflows/deploy.yml)
[![Website](https://img.shields.io/website?url=https%3A%2F%2Fblog.rayluna.dev&label=website)](https://blog.rayluna.dev/)
[![Last commit](https://img.shields.io/github/last-commit/leon-luna-ray/blog_cms/main)](https://github.com/leon-luna-ray/blog_cms/commits/main)
[![Python version](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2Fleon-luna-ray%2Fblog_cms%2Fmain%2Fpyproject.toml&query=%24.tool.poetry.dependencies.python&label=python&color=3776AB)](./pyproject.toml)

A technology and coffee blog with its own CMS, built with Django and Wagtail. I use it to write about the projects I'm working on and the coffee I'm drinking.

[🚀 https://blog.rayluna.dev/](https://blog.rayluna.dev/)

![Home page with a timeline of posts above the latest entries](./docs/images/home.jpg)

## Screenshots

### Post

![A coffee post with its photo, details and text on a log sheet](./docs/images/post.jpg)

### Dark mode

![Home page in dark mode, on navy graph paper](./docs/images/home-dark.jpg)

Screenshots of earlier designs are in [docs/images/archive/](docs/images/archive).

## Features

- **Posts:** written in the CMS with rich text, Markdown, code, math, image galleries and carousels.
- **Browsing:** posts by category, tag and date, plus search.
- **Comments:** readers can comment, with @mentions and emoji. Comments are managed in the CMS.
- **Contact forms:** built in the CMS, with reCAPTCHA and email notifications.
- **Dark mode:** follows the system setting until the reader picks one.

## Project structure

- [apps/](apps): the Django apps for the blog, comments, home page and search
- [blog_cms/](blog_cms): settings, templates, icons and the social card
- [frontend/](frontend): styles and Stimulus controllers, built with Webpack
- [docs/images/](docs/images): README images

## Development

```sh
# Frontend, keep it running
cd frontend && yarn install && yarn start

# Backend, in a second terminal
docker compose up --build
docker compose exec web python manage.py update_index  # once, for search
docker compose exec web python manage.py test
```

The site is on http://localhost:8000 and the CMS on http://localhost:8000/admin/.

## Production variables

Set these in Railway, on the web service.

| Variable | Required | Notes |
| --- | --- | --- |
| `RECAPTCHA_PUBLIC_KEY` | Yes | Site key. Create a **v2 "I'm not a robot" checkbox** key in the [reCAPTCHA admin](https://www.google.com/recaptcha/admin/create) and add the site's domain. |
| `RECAPTCHA_PRIVATE_KEY` | Yes | Secret key from the same place. Without both keys the app does not start when `DEBUG` is off. |
| `WAGTAILADMIN_BASE_URL` | No | The site's URL, without `/admin`. Used for links in CMS emails. Set it to `https://blog.rayluna.dev`. Defaults to `http://localhost:8000`. |
| `EMAIL_HOST` | No | SMTP server. Without it, contact form emails are only printed to the log. |
| `EMAIL_PORT` | No | Defaults to `587`. |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | With `EMAIL_HOST` | SMTP login. |
| `DEFAULT_FROM_EMAIL` | No | Sender address. Defaults to `webmaster@localhost`. |

## Technologies
### Backend
- Django
- Docker
- Postgres
- Python
- Railway
- Wagtail

### Frontend
- HTML5
- JavaScript
- Stimulus
- TailwindCSS
- Webpack

## Links

- URL: [https://blog.rayluna.dev/](https://blog.rayluna.dev/)
- App URL: [https://blogcms-rldev.up.railway.app/](https://blogcms-rldev.up.railway.app/)
- Repo: [https://github.com/leon-luna-ray/blog_cms/](https://github.com/leon-luna-ray/blog_cms/)

## Contact

Author: Ray Luna

- E-Mail: leon.luna.ray@gmail.com
- GitHub: [leon-luna-ray](https://github.com/leon-luna-ray/)
- Website: [https://www.rayluna.dev/](https://www.rayluna.dev/)
