

# Dynamic Container Security

A Python simulation integrating the **Fully Dynamic Hierarchical k-Center** algorithm with a **Container Security Orchestrator**. This project demonstrates how to maintain real-time, hierarchical security domains for ephemeral container workloads.

## Overview
Unlike static security solutions that re-cluster periodically (e.g., every 5 minutes), this implementation updates the security hierarchy **instantly** ($O(\log n)$) whenever a container starts or stops. It ensures that firewall rules and domain assignments are always valid, even during rapid auto-scaling events.

## Features
*   **Dynamic Data Structure:** Implements the $\alpha$-good family of sets (Schmidt & Sohler) for efficient clustering in low-dimensional Euclidean space.
*   **Real-time Policy Enforcement:** Determines if a container is a "Domain Head" (needs isolation) or a "Member" (inherits policies) immediately upon startup.
*   **Auto-Promotion:** If a Domain Head is terminated, a member container is automatically promoted to fill the gap, preserving the domain structure without re-calculation.
*   **Interactive Visualization:** Displays the clustering hierarchy, container types, and parent-child links dynamically.

## Requirements
*   Python 3.7+
*   NumPy
*   Matplotlib

## Installation

1.  Save the code provided in the previous step into a file named `dynamic_container_security.py`.
2.  Install the required packages:

```bash
pip install numpy matplotlib
```

## Usage

Run the script to execute the simulation:

```bash
python dynamic_container_security.py
```

### Visualization Guide
When the script runs, a window will appear displaying the security state:

*   **Blue Dots:** "Web" containers.
*   **Green Dots:** "Database" containers.
*   **Red Dots:** "Malicious" or outlier containers.
*   **Text "Head":** The cluster representative for the current hierarchy level ($k=3$).
*   **Black Lines:** The hierarchy tree connecting members to their domain heads.

### Console Output
The terminal logs the security events:
*   `[START]`: Container initialization and vectorization.
*   `[SECURITY]`: Decision logic (e.g., "JOIN DOMAIN" or "NEW DOMAIN HEAD").
*   `[STOP]`: Container termination and hierarchy promotion events.

## References
This implementation combines concepts from two research areas:
1.  **Algorithmic Foundation:** *Fully dynamic hierarchical diameter k-clustering and k-center* by Melanie Schmidt and Christian Sohler (arXiv:1908.02645).
2.  **Application Domain:** *CNSD-Par: container network isolation scheme based on behavioral similarity* by Xinfeng He and Ruifeng Miao (2025).

## License
This code is provided for educational and research purposes.