# GameVault

A gaming-account marketplace built with **Django** and **MongoDB**, created for the
IT7405 *Web Development with Non-Relational Databases* individual project.

GameVault lets a seller list a gaming account — its name, contact email, library of
games and price — and lets a buyer search the catalogue, purchase an account and
refund a purchase. Account data is stored as documents in MongoDB rather than in a
relational database, so the list of games is an embedded array and the primary key
is the MongoDB `ObjectId`.

## Demo video

Watch the GameVault walkthrough on YouTube: https://youtu.be/TWrqrNsHdMw

---

## Contents

1. [What the project does](#1-what-the-project-does)
2. [Technologies used](#2-technologies-used)
3. [Requirements](#3-requirements)
4. [Installation and running](#4-installation-and-running)
5. [Using GameVault](#5-using-gamevault)
6. [Project structure](#6-project-structure)
7. [The database](#7-the-database)
8. [Troubleshooting](#8-troubleshooting)
9. [Author](#9-author)

---

## 1. What the project does

### The three core functionalities

| # | Function | What it does |
|---|----------|--------------|
| 1 | **Browse and search** | Lists every account with its games, price and availability. One search box matches the account name, the email address or any game in the account's library, using a case-insensitive MongoDB `$regex`. |
| 2 | **Buy an account** | A Django form asks the buyer for an email address. On submit the account is marked as sold and the buyer, the email and the purchase time are recorded in the document. |
| 3 | **Refund an account** | Reverses a purchase: the account returns to *Available*, and the buyer email and purchase time are cleared from the document. |

### Supporting features

- **Django admin site**, customised with the GameVault header, a searchable and
  filterable account list, and a comma-separated input for the games array.
- **Server-side validation** — the buyer's email is validated by a Django form, the
  views accept only `POST` requests, and an account cannot be sold twice or refunded
  when it was never sold.
- **Bootstrap 5 interface** that is responsive from desktop down to a 414 px phone
  screen, with a custom dark theme, status pills and success/error alerts.
- **JavaScript** confirmation before a refund and double-submit prevention on the
  buy button.

---

## 2. Technologies used

| Layer | Technology |
|-------|------------|
| Language | Python 3.12 |
| Web framework | Django 5.2.19 |
| MongoDB backend | django-mongodb-backend 5.2.4 (official Django MongoDB backend) |
| Database driver | PyMongo 4.x (used directly for the catalogue search) |
| Database | MongoDB Community Server 9.0 |
| Front end | HTML5, CSS3, Bootstrap 5.3, custom CSS and vanilla JavaScript |
| Database tools | mongosh, MongoDB Compass (optional) |

> **Note on the backend.** The project uses the official `django-mongodb-backend`
> package rather than Djongo, following the approach taught in Lab 9. The admin,
> auth and contenttypes apps are mapped to `GameVault/mongo_migrations/` and every
> model uses `ObjectIdAutoField` as its primary key.

---

## 3. Requirements

Before starting, install:

- **Python 3.12** (the project was built with 3.12.16). A Conda environment is
  recommended.
- **MongoDB Community Server 9.0**, installed as a Windows service, listening on
  `mongodb://localhost:27017/`.
- **mongosh** (optional, but useful for inspecting the database).

Everything else is installed with `pip` in the next section.

---

## 4. Installation and running

### Step 1 — Make sure MongoDB is running

Check that the MongoDB service is started. In PowerShell:

```powershell
Get-Service MongoDB
```

The status should be `Running`. If it is not, start it with:

```powershell
Start-Service MongoDB
```

### Step 2 — Get the project

Clone the repository, or download it and open the folder that contains
`manage.py`:

```powershell
git clone https://github.com/Aliabdulla0220/IT7405-GameVault.git
cd IT7405-GameVault
```

### Step 3 — Create and activate the Python environment

Using Conda:

```powershell
conda create -n class-django python=3.12
conda activate class-django
```

Using plain Python instead:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### Step 4 — Install the dependencies

```powershell
pip install -r requirements.txt
```

This installs Django 5.2.19 and django-mongodb-backend 5.2.4, and pulls in PyMongo.

### Step 5 — Check the database settings

`GameVault/settings.py` connects to a local MongoDB server:

```python
DATABASES = {
    "default": {
        "ENGINE": "django_mongodb_backend",
        "HOST": "mongodb://localhost:27017/",
        "NAME": "gamevault_db",
    }
}
```

The database `gamevault_db` is created automatically on first use. If your MongoDB
server runs on a different host or port, change `HOST` here.

### Step 6 — Apply the migrations

```powershell
python manage.py migrate
```

This creates the collections and indexes for the `Account` model and for Django's
own admin, auth and contenttypes apps.

### Step 7 — Create an administrator account

```powershell
python manage.py createsuperuser
```

Choose a username, an email address and a password. This account is used to sign
in to the admin site and to add accounts to the catalogue.

### Step 8 — Create the game index (recommended)

The catalogue search matches games inside an array, so a multikey index makes it
fast. In `mongosh`:

```javascript
use gamevault_db
db.accounts_account.createIndex({ games: 1 }, { name: "by_game" })
```

The application works without this index, but the query planner then scans the
whole collection.

### Step 9 — Start the development server

```powershell
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in a browser. The admin site is at
**http://127.0.0.1:8000/admin/**.

---

## 5. Using GameVault

### Adding accounts

The repository does not include a database file, so the catalogue starts empty.
Add accounts in either of two ways.

**Through the admin site** — sign in at `/admin/`, open **Accounts → Add account**
and fill in the form. The games field accepts comma-separated values, for example:

```
Elden Ring, FIFA 23, Minecraft
```

**Through the Django shell** — useful for adding several accounts at once:

```powershell
python manage.py shell
```

```python
from decimal import Decimal
from accounts.models import Account

Account.objects.create(
    name="aliabdulla",
    email="aliabdulla@gmail.com",
    games=["Elden Ring", "FIFA 23", "Minecraft"],
    price=Decimal("120.00"),
)
```

### Searching the catalogue

Type a name, an email address or a game into the search box on the home page and
press **Search**. The search is case-insensitive and matches partial words, so
`elden` finds every account that owns Elden Ring, and `ali` finds every account
whose name or email contains those letters. If nothing matches, the page shows an
empty state with a link back to the full catalogue.

### Buying an account

Open any *Available* account, enter an email address in the purchase panel and
press **Buy now**. The account becomes *Sold*, the buyer's email and the purchase
time are stored in the document, and a success message names the account and the
address that was entered. An invalid email is rejected before the form is sent.

### Refunding an account

Open a *Sold* account and press **Refund account**. A confirmation dialog appears
before anything is changed. After the refund the account is *Available* again and
the buyer email and purchase time are cleared.

### The admin site

`/admin/` lists every account with its name, email, price, sold status and listing
date. The list can be searched by name or email and filtered by sold status. New
accounts are added from the same site, and the `games` array is entered as a
comma-separated list.

---

## 6. Project structure

```
IT7405-GameVault/
├── manage.py
├── requirements.txt
├── README.md
├── README.docx
├── GameVault/                  # Project configuration package
│   ├── settings.py             # MongoDB engine, ObjectId default, message tags
│   ├── urls.py                 # /admin/ and the accounts app
│   ├── wsgi.py
│   ├── asgi.py
│   └── mongo_migrations/       # Migrations for admin, auth and contenttypes
│       ├── admin/
│       ├── auth/
│       └── contenttypes/
├── accounts/                   # The application
│   ├── models.py               # Account model (embedded games array)
│   ├── views.py                # list, detail, buy, refund, PyMongo search
│   ├── forms.py                # BuyForm with email validation
│   ├── admin.py                # AccountAdmin: list display, filter, search
│   ├── urls.py                 # 24-character ObjectId routes
│   ├── apps.py                 # ObjectId configuration for each app
│   ├── migrations/
│   ├── templates/accounts/     # account_list.html, account_detail.html
│   └── static/
│       ├── css/style.css
│       └── js/main.js
└── templates/
    └── base.html               # Shared Bootstrap layout and navbar
```

The project follows Django's **MTV** pattern:

- **Models** — `accounts/models.py` defines `Account`.
- **Templates** — `templates/base.html` and `accounts/templates/accounts/*.html`.
- **Views** — `accounts/views.py`, which handles search, detail, buy and refund.

---

## 7. The database

| Item | Value |
|------|-------|
| Database | `gamevault_db` |
| Collection | `accounts_account` |
| Primary key | MongoDB `ObjectId`, generated automatically |
| Indexes | `_id_`, `accounts_account_email_*_uniq` (unique, created by Django), `by_game` (multikey) |

A stored document looks like this:

```javascript
{
  _id: ObjectId("6b1bfafa2e5c9c3de327e0fb"),
  name: "aliabdulla",
  email: "aliabdulla@gmail.com",
  games: ["Elden Ring", "FIFA 23", "Minecraft"],
  price: Decimal128("120.00"),
  is_sold: false,
  buyer_email: "",
  purchased_at: null,
  listed_at: ISODate("2026-12-10T18:00:00Z")
}
```

The list of games is **embedded** in the account document rather than stored in a
separate collection, because the games belong to that account and are always read
with it. The `by_game` index is multikey, so MongoDB stores one index key per array
element and a query for a single game can find the matching accounts directly.

---

## 8. Troubleshooting

| Problem | Cause and fix |
|---------|----------------|
| `ServerSelectionTimeoutError` or "connection refused" | MongoDB is not running. Start the service: `Start-Service MongoDB`. |
| `Port 8000 is already in use` | Another server is running. Use a different port: `python manage.py runserver 8001`. |
| Admin page opens but has no styling | Static files are served by the development server; make sure `DEBUG = True` in `settings.py`. |
| `ModuleNotFoundError: django_mongodb_backend` | The dependencies were installed in a different environment. Activate the environment and run `pip install -r requirements.txt` again. |
| The catalogue is empty | The database holds no documents yet. Add accounts through `/admin/` or the Django shell (see section 5). |

---

## 9. Author

**Ali Abdulla** — student ID 202407531
IT7405 Web Development with Non-Relational Databases
Individual Project, 2026
