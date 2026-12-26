# Wagtail Blog CMS

This is a full stack CMS web application for my technology and coffee blog. I use it to write about what projects I'm working on. This project is in development.

[https://blogcms-rldev.up.railway.app/](https://blogcms-rldev.up.railway.app/)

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
- Sass
- Stimulus
- TailwindCSS
- Webpack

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
