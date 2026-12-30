# Closet outfit recommender (Django)

## Start

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 manage.py makemigrations wardrobe
python3 manage.py migrate
python3 manage.py runserver
```

Routes: `GET /health`, `GET /closet`, `POST /closet/items`, `DELETE /closet/items/{id}`, `POST /closet/items/{id}/image`, `POST /recommendations`, and `POST /recommendations/from-photo`.

Add item JSON such as `{"name":"Blue shirt","category":"top","color":"blue","style":"casual","occasion":"everyday"}`. Image forms should use multipart field `image`. Items use SQLite and uploaded closet images are stored under `media/`. Recommendation ranking is in `app/recommender.py` and uses item category, color, style, and occasion. The reference photo is accepted, but visual analysis is not wired up yet.

## Local sample wardrobe

Run `python manage.py migrate` followed by `python manage.py seed_wardrobe`.
The seed command adds five bundled sample pieces and preserves existing matching items.
Photos and credits are in `wardrobe/seed_images/`. The database and uploaded media stay on your computer. The interface uses local assets.

## Adding a local vision model

The current recommender estimates color and texture with Pillow and uses manually entered style labels. It does not identify garments automatically.

A starting option is CLIP with Hugging Face Transformers. It can compare a photo with text labels such as "a casual shirt" and "an elegant blazer", or produce image embeddings for similarity matching. See https://huggingface.co/docs/transformers/tasks/zero_shot_image_classification .

1. Create a separate environment for model dependencies and install `transformers[torch]` and Pillow.
2. Download a public CLIP checkpoint such as `openai/clip-vit-base-patch32` once while online and save it to a local directory.
3. Load the checkpoint from that directory with `local_files_only=True`. Run inference on the computer hosting Django.
4. Add a service that compares uploaded photos against category and style descriptions. Show suggested labels for the user to confirm, then store them with the item.
5. For visual similarity, cache image embeddings per item and compare them with the reference image embedding. Combine similarity with the existing color and style scores.

The initial download needs internet access and storage. CPU inference is possible but can be slower. The model is not installed or connected yet. For photos containing several garments, a separate object detection or segmentation step may be useful.

## Local CLIP integration

The project loads CLIP from `models/clip-vit-base-patch32` when available.
Install optional dependencies with `pip install -r requirements-vision.txt`.
The checkpoint files must include the model weights, config and tokenizer files.
Inference loads with `local_files_only=True` and runs on the local CPU.
The recommender combines image similarity with its existing scores. The model
also suggests a style for uploaded reference images. Category selection remains
under the user's control. Similarity is a visual heuristic and does not guarantee
that two different garments coordinate well. If CLIP is unavailable, the
existing color and style scoring remains available.
