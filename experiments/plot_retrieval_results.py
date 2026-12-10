import matplotlib.pyplot as plt

experiments = ["A (500/50)", "B (800/100)", "C (1000/150)"]
hit_rates = [81.25, 87.50, 93.75]

plt.figure(figsize=(8, 5))

bars = plt.bar(experiments, hit_rates)

plt.title("Retrieval Hit Rate Comparison")
plt.xlabel("Chunk Size / Overlap")
plt.ylabel("Hit Rate (%)")
plt.ylim(0, 100)

for bar, rate in zip(bars, hit_rates):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 1,
        f"{rate:.2f}%",
        ha="center"
    )

plt.tight_layout()

plt.savefig(
    "experiments/results/retrieval_hit_rate.png",
    dpi=300
)

plt.show()

print("Chart saved successfully!")