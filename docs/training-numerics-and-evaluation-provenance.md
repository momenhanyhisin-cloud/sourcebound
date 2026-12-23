# Training-run, numerics and evaluation provenance

A checklist for sourcebound, 2026-12-23. It is grounded in *Dive into Deep Learning* (2nd ed., 2026), units K822–K934, and adds no rule or measured result. Existing rules, tests and the v0.2.0 release are unchanged.

Sourcebound already records where a claim comes from. This note asks the same question for a model claim: which run, which data split, which precision, which evaluation mode produced the number? The note proposes S-TR1–S-TR6 as fields to record when a model result is cited.

## S-TR1 — Data and preprocessing provenance

Record the dataset version, the split rule and the split size, and whether every learned transform was fit only on the training split. Standardization, missing-value imputation, tokenizer or BPE vocabulary training are all fit steps; fitting on the whole corpus leaks test information (D2L K823, K847; PDF pp. 99, 596). The record should include the seed or hash that reproduces the split, the preprocessing script version, and the number of records dropped with the reason. A reported "clean test set" is a claim that needs this record.

## S-TR2 — Seed, determinism and hardware non-determinism

Record the global seed, the data-loader worker seeds, the framework and CUDA version, and whether deterministic algorithms were requested. Even with fixed seeds, floating-point addition is not associative: parallel reductions on different hardware or different thread counts can produce slightly different sums, and some GPU operations are non-deterministic (D2L K836, K879; pp. 376, 1082). A run should be called "exactly reproducible on the same stack" only when that stack is recorded; otherwise call it "seed-controlled" and report the observed spread across repeats.

## S-TR3 — What is inside a checkpoint

A checkpoint that stores only model weights cannot resume training or reproduce the exact batch order. A full training checkpoint also contains optimizer state (for Adam, two moment buffers), learning-rate scheduler state, random-number-generator state and the data step (D2L K837, K934; pp. 385, 348). `safetensors` stores tensors without executing arbitrary code, which is useful for distribution, but it does not carry optimizer or RNG state. A model card that cites a checkpoint should say which kind it is.

## S-TR4 — Numerics and effective batch

Record the numeric format of weights, activations and gradient accumulation (fp32, fp16, bf16, tf32), whether mixed precision used a loss scale, the micro-batch size, the accumulation steps and the effective batch. Loss scaling and precision changes alter which minimum is reached, not only speed (D2L K836; p. 376). A memory figure should state whether it counts parameters only, parameters plus gradients plus optimizer state, or activations as well: fp32 Adam needs at least 16 bytes per parameter for weights, gradients and two moments before any activation (K934; p. 348). An unexplained "fits on one GPU" is not a provenance record.

## S-TR5 — Compute path and memory-saving changes

Operator fusion, CUDA graph capture, activation checkpointing, gradient accumulation and sharding change peak memory and sometimes arithmetic order (D2L K879–K881; pp. 1082–1125). They do not change the objective on paper, but they can change the numerics of a finite run. Record which were enabled, the GPU topology and whether the reported time is wall-clock for training, compilation, or evaluation only. Serving measurements (latency, throughput) must state batch size, input length and hardware (K931; p. 3004).

## S-TR6 — Evaluation protocol is part of the result

Report the model mode (dropout off, normalization running statistics), the test split, whether the test set was opened before the model was frozen, the metric implementation, the decoding parameters for generative outputs and the number of samples. For RL or preference-tuned models, the reward or verifier is not an independent evaluation: the policy can exploit its loophole, and KL regularization limits drift without making the reward true (K894; p. 1455). For offline data (offline RL, recommender logs), report coverage: a policy value outside the logged action support is not identified (K893; p. 1439). These fields let a reader reproduce the number or see why it cannot be reproduced.

## Use

S-TR1–S-TR6 are reporting fields, not automated checks. A later machine-readable schema may map them to `numeric` or a new `run` record; this note does not change the schema, lint rules, fixtures or the 107 tests.