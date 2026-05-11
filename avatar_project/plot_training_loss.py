import re
import matplotlib.pyplot as plt

log_file = "training_log.txt"

losses = []
steps = []

with open(log_file) as f:
    step = 0
    for line in f:
        match = re.search(r"'loss': ([0-9.]+)", line)
        if match:
            loss = float(match.group(1))
            losses.append(loss)
            steps.append(step)
            step += 1

plt.figure(figsize=(8,5))
plt.plot(steps, losses)

plt.title("Training Loss Curve")
plt.xlabel("Training Step (logged)")
plt.ylabel("Loss")
plt.grid(True)

plt.savefig("training_loss.png")
plt.show()
