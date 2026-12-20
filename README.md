# Biker Group Ride Planner India

A Django web application for Indian motorcycle riders to create biker groups, schedule weekend and highway rides, manage RSVPs, and track activity through a staff dashboard.

## Features

- **Rider Accounts & Profiles**: Sign up, log in, and manage bike model, city, phone number, and profile photo.
- **Biker Groups**: Browse, search, create, join, and manage local rider clubs.
- **Rides & RSVPs**: Create public or group rides with start/end locations, meeting points, route descriptions, max rider limits, and RSVP status (`Going`, `Maybe`, `Not Going`).
- **Staff Dashboard**: Overview panel for staff users to monitor groups, rides, and riders.
- **Sample Data Command**: `python manage.py seed_data` populates sample Indian biker groups, rides, RSVPs, and demo accounts.

## Local Setup

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data   # optional: loads demo data
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Run Directly on GitHub (Codespaces)

1. Open this repository on GitHub and click **`<> Code` → Codespaces → Create codespace on main**.
2. The included `.devcontainer/devcontainer.json` automatically installs dependencies, runs migrations, seeds sample data, and starts the Django server on port `8000`.
3. When the preview opens (or click the globe icon next to port `8000` in the **Ports** tab), you can browse and log in immediately (CSRF is pre-configured for `*.app.github.dev`).

Seeded demo accounts from `seed_data`:
- **Admin**: `admin` / `admin123`
- **Staff**: `staff` / `staff123`
- **Riders**: `rahul_biker`, `priya_rider`, `vikram_royalenfield` / `biker123`

## Deploy Live on Render (Free Tier)

This repo includes `render.yaml` and `build.sh` for one-click deployment on [Render](https://render.com/):

1. Go to the [Render Dashboard](https://dashboard.render.com/) and click **New → Blueprint**.
2. Connect this GitHub repository.
3. Render automatically reads `render.yaml` and provisions:
   - A free Python web service (`gunicorn biker_ride_planner.wsgi:application`)
   - A free PostgreSQL database wired to `DATABASE_URL`
   - Automatic `SECRET_KEY`, `DEBUG=False`, `collectstatic`, and `migrate`
4. Click **Apply**. Once deployed, Render gives you a live `https://<your-app>.onrender.com` URL.

### Optional: Load Demo Data or Create Admin on Render

From the Render service **Shell** tab (or using a one-off job if shell isn't available on your plan):

```bash
python manage.py createsuperuser
# or load demo users, groups, and rides:
python manage.py seed_data
```

> **Note:** On Render's free tier, web services spin down after 15 minutes of inactivity (first load takes ~30–60s), free PostgreSQL databases expire after 30 days, and uploaded `media/` files are ephemeral (use cloud storage like Cloudinary/S3 for persistent uploads).
