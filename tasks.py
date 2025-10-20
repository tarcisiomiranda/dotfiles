from datetime import datetime
from pathlib import Path
from invoke import task
import os


def load_env():
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

load_env()

IMAGE_NAME = "ghcr.io/tarcisiomiranda/invoke"
DOCKERFILE = "Dockerfiles/invoke.dockerfile"
TAG = "7.0.0"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")


def get_cache_buster():
    return str(int(datetime.now().timestamp()))


@task
def build(c):
    print("Building image with Buildah...")
    cache_buster = get_cache_buster()

    cmd = (
        f"buildah bud "
        f"--layers "
        f"-t {IMAGE_NAME}:{TAG} "
        f"-f {DOCKERFILE} "
        f"--build-arg CACHE_BUSTER={cache_buster} "
        f"."
    )

    c.run(cmd, pty=True)
    print(f"✓ Image built: {IMAGE_NAME}:{TAG}")


@task
def push(c):
    if GITHUB_TOKEN:
        print("Logging in to GitHub Container Registry...")
        username = "tarcisiomiranda"
        c.run(
            f"echo {GITHUB_TOKEN} | podman login ghcr.io -u {username} --password-stdin",
            hide='stdout'
        )
        print("✓ Login successful")

    print("Pushing image to registry with Podman...")
    cmd = f"podman push {IMAGE_NAME}:{TAG}"
    c.run(cmd, pty=True)
    print(f"✓ Image pushed: {IMAGE_NAME}:{TAG}")


@task(pre=[build, push])
def all(c):
    print("✓ Build and push completed successfully!")


@task
def clean(c):
    print("Removing local image...")

    result = c.run(f"podman rmi {IMAGE_NAME}:{TAG}", warn=True)

    if result.ok:
        print(f"✓ Image removed: {IMAGE_NAME}:{TAG}")
    else:
        print(f"⚠ Unable to remove image (maybe it doesn't exist)")


@task
def inspect(c):
    print(f"Inspecting image {IMAGE_NAME}:{TAG}...")
    c.run(f"podman inspect {IMAGE_NAME}:{TAG}", pty=True)


@task
def images(c):
    print("Listing local images...")
    c.run(
        f"podman images | grep -E '(REPOSITORY|{IMAGE_NAME.split('/')[-1]})'", pty=True
    )


@task
def login(c, registry="ghcr.io"):
    print(f"Logging in to registry {registry}...")
    c.run(f"podman login {registry}", pty=True)


@task
def help(c):
    print(
        """
Available commands:
  inv build      - Build image with Buildah (using --layers)
  inv push       - Push image to registry with Podman
  inv all        - Build and push image (build + push)
  inv clean      - Remove local image
  inv inspect    - Inspect built image
  inv images     - List related local images
  inv login      - Login to registry
  inv help       - Display this help message

Current configuration:
  Image: {IMAGE_NAME}:{TAG}
  Dockerfile: {DOCKERFILE}

Examples:
  inv build              # Build image
  inv push               # Push to registry
  inv all                # Build and push
  inv login              # Login to registry
    """.format(
            IMAGE_NAME=IMAGE_NAME, TAG=TAG, DOCKERFILE=DOCKERFILE
        )
    )
