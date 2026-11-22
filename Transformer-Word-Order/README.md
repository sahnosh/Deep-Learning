# Transformer Word Order Classification

A simple Transformer encoder built in PyTorch to answer: **Did the student help the teacher?** The project compares a model with learned position embeddings against the same architecture without position information.

## Notebook

Open [Transformer_Word_Order_Assignment_Completed.ipynb](Transformer_Word_Order_Assignment_Completed.ipynb) in Jupyter or Google Colab and run all cells in order. Requirements: Python, PyTorch, and Matplotlib, plus Jupyter for local notebook use. The synthetic dataset is generated inside the notebook; no dataset download or GPU is required.

## Design and results

- One encoder block, one attention head, 32-dimensional embeddings, and a 32-64-32 feed-forward network.
- 18 five-token sentences: 14 training examples and 4 held-out test examples.
- Adam optimizer, 100 epochs, learning rate 0.005, and seed 42.
- Executed result: **100% test accuracy with positions; 50% without positions**.
- Includes an attention heatmap, paired-logit comparisons, a changed-input experiment, and written answers to all five assignment questions.

These results apply only to a small controlled word-order task. A second-word shortcut can solve this dataset; the notebook discusses why this does not establish general language understanding.
