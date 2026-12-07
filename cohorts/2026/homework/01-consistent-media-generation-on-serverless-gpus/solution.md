# Homework 1: end-to-end Sana example

This solution uses Sana on a Nebius Serverless AI Endpoint. It creates ten distinct red-panda storybook images and writes a `metrics.json` containing the ten request times, median, measured model-readiness wait, and projected cost. You must run it in your own Nebius project; the repository cannot supply your personal billing price or GPU timings.

## 1. Start the Endpoint

Complete the Nebius account and credit setup in the [Module 1 guide](../../../../01-consistent-media-generation-on-serverless-gpus/README.md). Deploy the [Sana Endpoint template](https://console.nebius.com/serverless/endpoint/create?template=sana), which uses an L40S preemptible GPU by default. Note the GPU, region, billing type, and the Endpoint's `created_at` and `started_at` timestamps. Keep the Endpoint token private.

## 2. Install dependencies

From the repository root:

```powershell
uv sync --extra notebooks
```

Wait for the Endpoint to show `RUNNING`, then run the script below promptly so the measured wait to model readiness represents the startup as closely as possible.

## 3. Generate ten assets and record the run

Use your actual values for startup duration and hourly price. Startup is `started_at - created_at`, in seconds. The hourly price must match the run's GPU, region, and spot/regular billing basis; spot prices can change. Check Nebius pricing and Billing → Usage rather than copying a sample price.

```powershell
uv run python .\01-consistent-media-generation-on-serverless-gpus\code\homework1_sana.py `
  --startup-s  <STARTUP_SECONDS> `
  --gpu L40S `
  --price-per-hour <USD_PER_HOUR> `
  --billing spot `
  --region <YOUR_NEBIUS_REGION>
```

The script asks for the Endpoint URL and token securely. It writes ten PNG files and `metrics.json` to a timestamped `runs/homework1-sana/` folder. The generation latency is measured end-to-end from the laptop, so it includes network time. Copy the median and 1,000-asset projection printed by the script. For an Endpoint, include any billed idle time in the fixed cost if it remained running after the measured work.

Stop the Endpoint in the Nebius console as soon as the run finishes. The Endpoint continues billing while `RUNNING`, including idle time.

## 4. Submit these answers

1. **Idea:** I created a series of storybook images featuring a curious red panda exploring a moonlit forest. I chose this idea because it lets me build a playful, connected visual world while varying the scenes across the 10 images.
2. **Model:** Sana (`Efficient-Large-Model/Sana_1600M_1024px_diffusers`).
3. **Modality:** Image.
4. **Run method:** Endpoint.
5. **GPU:** Use the GPU shown in your Endpoint configuration (the template defaults to L40S).
6. **Median generation time:** Use `median_generation_s` in the generated metrics file, in seconds.
7. **Projected cost per asset at N=1000:** Use `cost.projected_compute_usd_per_asset.1000` in the metrics file, in USD.

The projection follows Lesson 05: `F/N + c`, where `F = (startup seconds + readiness/model-load seconds) × hourly price / 3600`, and `c = median generation seconds × hourly price / 3600`. For `N=1000`, the script computes `(F / 1000) + c`. This is a projection from your measurements and the entered hourly price; compare with Nebius Billing → Usage for actual charges.

## 5. Learning-in-public post

Attach one of the generated images, replace the bracketed fields with values from your run, and share the post link with your homework:

```text
Completed Module 1 of Production AI Agents for Generative Media!

I ran Sana on Nebius Serverless AI and generated a set of storybook images of a curious red panda exploring a moonlit forest. The median generation time was [Z] seconds per image. At 1,000 images, the projected cost is about $[X] per image.

I chose this idea because it lets me build a playful, connected visual world while varying the scenes across the 10 images.

My code: [LINK TO YOUR PUBLIC CODE OR COURSE REPOSITORY]

@DataTalksClub @Nebius
```

Do not post Endpoint tokens, bucket keys, or credentials. Delete any run output you no longer need, and check Billing → Usage after the run.
