import matplotlib.pyplot as plt


def create_dashboard_charts(item_names, item_quantities, statuses, status_counts):
    """
    Create dashboard with bar and pie charts

    Args:
        item_names: List of product names
        item_quantities: List of quantities for each item
        statuses: List of stock status labels (In Stock, Low Stock, Out of Stock)
        status_counts: List of item counts for each status

    Returns:
        matplotlib figure with 2 subplots
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 3.5), dpi=75)
    fig.patch.set_facecolor("white")

    # Bar chart - Item Quantities
    bar_colors = [
        "#3B82F6",
        "#10B981",
        "#F59E0B",
        "#EF4444",
        "#8B5CF6",
        "#EC4899",
        "#06B6D4",
        "#F97316",
    ]
    colors = [bar_colors[i % len(bar_colors)] for i in range(len(item_names))]
    bars = ax1.bar(item_names, item_quantities, color=colors)
    ax1.set_title("Item Quantities", fontsize=12, fontweight="bold", color="#1F2937")
    ax1.set_ylabel("Quantity", color="#6B7280")
    ax1.grid(axis="y", alpha=0.3)
    ax1.set_facecolor("#FAFAFA")
    # Rotate labels if many items
    if len(item_names) > 4:
        ax1.tick_params(axis="x", rotation=30)
    # Add value labels on bars
    for bar, qty in zip(bars, item_quantities):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            str(int(qty)),
            ha="center",
            va="bottom",
            fontsize=9,
            color="#1F2937",
        )

    # Pie chart - Stock Status
    pie_colors = {
        "In Stock": "#10B981",
        "Low Stock": "#F59E0B",
        "Out of Stock": "#EF4444",
        "No Items": "#9CA3AF",
    }
    slice_colors = [pie_colors.get(s, "#6B7280") for s in statuses]
    wedges, texts, autotexts = ax2.pie(
        status_counts,
        labels=statuses,
        autopct="%1.0f%%",
        colors=slice_colors,
        startangle=90,
        textprops={"fontsize": 10},
    )
    for t in autotexts:
        t.set_fontweight("bold")
    ax2.set_title("Stock Availability", fontsize=12, fontweight="bold", color="#1F2937")

    plt.tight_layout()

    return fig
