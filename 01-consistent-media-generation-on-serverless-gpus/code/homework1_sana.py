"""Generate ten Sana images through a Nebius Endpoint and estimate per-image cost."""
from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

import common
from image import ImageGenerator
from models import SANA


PROMPTS = [
    "storybook illustration of a curious little red panda discovering a glowing blue mushroom in a moonlit forest, soft watercolor, warm expressive face, no text",
    "storybook illustration of the same curious little red panda crossing a tiny wooden bridge over a moonlit stream, soft watercolor, no text",
    "storybook illustration of the same curious little red panda meeting a firefly beside a fern, moonlit forest, soft watercolor, no text",
    "storybook illustration of the same curious little red panda looking up at a giant old tree under the stars, soft watercolor, no text",
    "storybook illustration of the same curious little red panda following sparkling pawprints through the moonlit forest, soft watercolor, no text",
    "storybook illustration of the same curious little red panda finding a hidden pond reflecting the full moon, soft watercolor, no text",
    "storybook illustration of the same curious little red panda sharing berries with a tiny hedgehog, moonlit forest, soft watercolor, no text",
    "storybook illustration of the same curious little red panda climbing a mossy hill to see the sunrise, soft watercolor, no text",
    "storybook illustration of the same curious little red panda sheltering beneath a red leaf in gentle rain, forest, soft watercolor, no text",
    "storybook illustration of the same curious little red panda returning home with a glowing firefly lantern, forest cottage, soft watercolor, no text",
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--startup-s", type=float, required=True,
                        help="Nebius Endpoint created_at → started_at duration in seconds")
    parser.add_argument("--gpu", required=True, help="GPU name from the Endpoint configuration")
    parser.add_argument("--price-per-hour", type=float, required=True,
                        help="USD/hour actually paid; use the applicable spot/on-demand price")
    parser.add_argument("--idle-s", type=float, default=0.0,
                        help="Billable idle seconds after the final asset and before stopping the Endpoint")
    parser.add_argument("--billing", choices=("spot", "regular"), required=True)
    parser.add_argument("--region", required=True)
    args = parser.parse_args()
    if args.startup_s < 0 or args.price_per_hour < 0 or args.idle_s < 0:
        parser.error("startup, idle time and hourly price must be nonnegative")

    base_url, token = common.setup_endpoint()
    folder = common.output_dir(Path("runs") / "homework1-sana")
    # The endpoint is already RUNNING. This measures RUNNING → model-ready.
    t0 = time.perf_counter()
    common.wait_ready(base_url, token, deadline_s=600)
    ready_wait_s = time.perf_counter() - t0
    generator = ImageGenerator(base_url, token, model=SANA.model)

    latencies: list[float] = []
    assets: list[dict] = []
    for i, prompt in enumerate(PROMPTS, start=1):
        path = generator.generate_image(
            prompt,
            out=folder / f"asset-{i:02d}.png",
            seed=7,
            size="512x512",
            num_inference_steps=20,
            guidance_scale=4.5,
        )
        latencies.append(float(generator.last_s))
        assets.append(common.asset_record(path))

    result = common.metrics(
        {
            "model": SANA.model,
            "idea": "A curious red panda explores a moonlit storybook forest",
            "region": args.region,
            "gpu": args.gpu,
            "billing": args.billing,
            "price_per_hour_usd": args.price_per_hour,
            "idle_s": args.idle_s,
            "size": "512x512",
            "num_inference_steps": 20,
            "guidance_scale": 4.5,
            "asset_count": 10,
            "prompts": PROMPTS,
        },
        "endpoint",
    )
    result.update(
        startup_s=args.startup_s,
        ready_wait_s=ready_wait_s,
        load_s=ready_wait_s,
        latency_s=latencies,
        assets=assets,
        status="completed",
        median_generation_s=statistics.median(latencies),
        cost=common.calculate_cost(
            args.startup_s, ready_wait_s, latencies, args.price_per_hour,
            counts=(10, 1000), idle_s=args.idle_s,
        ),
    )
    metrics_path = folder / "metrics.json"
    common.write_json(metrics_path, result)
    print(f"\nSaved 10 images and timings: {folder.resolve()}")
    print(f"Median generation: {result['median_generation_s']:.3f} s")
    print(f"Projected cost/image at N=1000: ${result['cost']['projected_compute_usd_per_asset']['1000']:.6f}")
    print(f"Run record: {metrics_path.resolve()}")
    print("Stop the Endpoint now; include any idle time in your cost if it stayed RUNNING.")


if __name__ == "__main__":
    main()
