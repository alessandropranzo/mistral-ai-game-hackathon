---
title: Remote Parenting
emoji: 👶
colorFrom: blue
colorTo: yellow
sdk: static
pinned: false
short_description: You don’t control the character!
---

You play a parent. You leave the house, leaving a note with instructions to your child. 
You win if your child survives the day without you.
You get more points for shorter instructions and quicker solutions.

## Technical Stack
- The game is built on unity.
- We generated sound effects using elevenlabs.
- The agent is controlled by Mistral Pixtral Large called through an API directly on C#. The agent receives a text encoding of the environment and user input and finds a suitable sequence of actions.
- We evaluated different models. You can find our results in our resarch paper "Comparing Multi-Modal and Language Model Spatial Reasoning in Discrete Environments" here in the repository.