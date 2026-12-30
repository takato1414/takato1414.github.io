---
title: "Invited Talk and Best Poster Award at the Humanoids 2026 Workshop on the Human–Robot Boundary"
date: 2026-12-07
tags:
  - Talks
  - Conferences
  - Awards
---

On December 7, 2026, I gave an invited talk and joined the panel at **Designing the Human-Robot Boundary: From Human Guidance to Robot Autonomy in Real-World Deployment**, a **Humanoids 2026** workshop in Santa Clara, California. My coauthors and I presented two posters. Our work on predicting collision risk and correcting robot actions received the workshop’s **Best Poster Award**.

<!--more-->

## Invited talk

**Sliding the Human–Robot Boundary: From Cybernetic Avatars to Physical AI**

Who controls a robot’s body, and when? Even within a single task, a person may want to take direct control at one moment and let the robot act independently the next. Drawing on our work on cybernetic avatars in Japan’s Moonshot program, I discussed how this boundary can shift between teleoperation, shared control, supervised autonomy, and full autonomy.

In navigation with a brain–machine interface, for example, the robot adjusts how much assistance it provides based on how confidently it can infer the operator’s destination. I also discussed how robots can anticipate failures in their own actions and let people know which stage of a task they are carrying out.

## Poster presentations

### Avoiding collisions during action generation (Best Poster Award)

**Inference-Time Correction of Flow Matching Policies via Collision Risk Prediction**

Takato Horii, Sizhe Li, Tatsuya Aoki

We trained a model to predict collision risk from the robot’s past experience, including failed attempts. When the predicted risk exceeds a threshold, we adjust the flow matching policy’s vector field during action generation. We keep only the component of the correction perpendicular to the original flow direction. This helps the robot avoid collisions while preserving progress on the task, without retraining the policy.

### Teaching a robot through physical guidance

**Toward Few-Shot Adaptation of Foundation Robot Policies through Physical Human Correction**

Yusuke Yamada, Kazuki Miyazawa, Takato Horii

We studied a humanoid carrying an object past an obstacle it had never encountered during training. A person physically guided the robot through the part of the motion that needed correction. An auxiliary policy learned from a few such interventions and took over from the vision–language–action (VLA) model only in the region where it had learned the correction with high confidence.

See the [workshop program](https://human-robot-boundary.github.io/humanoids2026/) and the [MIRAI Humanoid report](https://mirai-humanoid.jp/en/news/2026-12-09-humanoids2026/) for more details and a photo of the award ceremony.
