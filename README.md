# Things To Get Me wishlist skill

Turn product links, copied shopping-page text or gift ideas into a wishlist file ready to import into [Things To Get Me](https://www.thingstogetme.com/). This is an independent community skill, not an official Things To Get Me integration.

## Using the skill

Once it has been installed in a supported assistant, just ask in ordinary language. You don't need to know what a CSV is or mention the skill by name.

> Can you add a blue insulated water bottle and a green pocket notebook to my Things To Get Me gift list?

The assistant researches the products, creates a downloadable file with purchase links and images, and gives you short import instructions. For adding to an existing list, it creates a file containing only the new items. It does not make purchases or upload anything to your wishlist without authorization.

1. Download the file from the assistant's response.
2. Open your Things To Get Me list.
3. Open **Import** (under **More** on mobile). Find **Upload a CSV file** and choose the downloaded file from Downloads (or wherever your browser saved it). You do not need to open or edit the file.
4. Check that your items, links and images appear.

## Install in Codex

Clone the skill into your user skills directory (one-time setup):

```sh
git clone https://github.com/nrblaney/things-to-get-me.git "${CODEX_HOME:-$HOME/.codex}/skills/things-to-get-me"
```

Start a new Codex session if necessary. The assistant can select the skill automatically when asked about Things To Get Me, or you can explicitly invoke `$things-to-get-me`. Other environments that support the Agent Skills format can use the same `SKILL.md` and `scripts/` folder according to their own installation instructions.

To update a Git-cloned installation, run `git -C "${CODEX_HOME:-$HOME/.codex}/skills/things-to-get-me" pull`.

## CSV format

The confirmed import schema is:

```csv
name,note,quantity,url,image,price,priority,category
```

The bundled `scripts/build_csv.py` needs only Python's standard library. It converts a JSON array of products into the correct CSV and validates an existing file; it does not access your account. The skill tells the assistant how to research product details and verify image URLs separately.

- Quantity: a positive integer or `unlimited`
- Priority: `high`, `medium`, or `low`
- Image: an actual public image URL
- Price: a plain number, no currency symbol

Prices and product availability may change. The skill distinguishes observed prices and images from unverified ones. The live import depends on the site's current behavior.
