# Ubuntu Setup Guide — NPTEL 106104182

This workspace is designed to run smoothly on low-RAM/low-CPU Ubuntu Linux machines. **All core labs run purely in Python 3** without Docker or Mininet. Install heavy tools only if you want optional hands-on experiments.

---

## 1. Core Python Environment (Required, Lightweight)

Install system packages for Python virtual environments and run the automated setup script:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip

chmod +x setup/setup_env.sh
./setup/setup_env.sh

# Activate in every new terminal session:
source .venv/bin/activate
```

Verify the environment:

```bash
python3 -c "import networkx; print('networkx:', networkx.__version__)"
```

> **Note on PySpark (Week 8):** `pyspark` is kept optional in `setup/requirements.txt` because it requires Java (OpenJDK 17) and ~512 MB+ RAM. To run `spark_pagerank.py` on real PySpark:
> ```bash
> sudo apt install -y openjdk-17-jre-headless
> source .venv/bin/activate
> pip install pyspark
> ```

---

## 2. Mininet & Open vSwitch (Optional — Week 2)

For running `weeks/week02_network_sdn/labs/mininet_topology.py` with real Linux network namespaces (requires `sudo`):

```bash
sudo apt update
sudo apt install -y mininet openvswitch-switch
sudo service openvswitch-switch status

# Quick sanity test
sudo mn --test pingall
```

If you cannot run Mininet (no root or constrained VM), use `sdn_flow_sim.py`, which runs purely in Python 3 with zero root privileges.

---

## 3. Docker & Docker Compose (Optional — Weeks 3, 6, 8)

Only needed if you want to spin up real Apache ZooKeeper, Apache Cassandra, or Apache Kafka containers with low-memory JVM limits (`-Xmx256m`).

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker "$USER"
# Log out and log back in (or run: newgrp docker)

# Start services ONE AT A TIME on low-RAM laptops:
docker compose -f setup/docker-compose.yml up -d zookeeper
docker compose -f setup/docker-compose.yml ps

# Stop when finished to reclaim RAM:
docker compose -f setup/docker-compose.yml down
```

---

## 4. TeX Live (Optional — Compiling the LaTeX Book)

To compile `book/main.tex` into `book/CCDS_106104182_Book.pdf`:

```bash
sudo apt update
sudo apt install -y texlive-latex-base texlive-latex-recommended \
  texlive-latex-extra texlive-pictures texlive-fonts-recommended

chmod +x book/compile.sh
./book/compile.sh
```

- `texlive-pictures` provides `tikz` and `pgf` for architecture/protocol diagrams.
- `texlive-latex-extra` provides `booktabs`, `enumitem`, `tcolorbox`, `titlesec`, etc.

---

## 5. Troubleshooting

| Issue | Fix |
| :--- | :--- |
| `python3 -m venv` fails | `sudo apt install -y python3-venv` |
| `docker permission denied` | Run `sudo usermod -aG docker $USER` and re-login |
| Container killed (Exit 137 / OOM) | Run only one service at a time (`zookeeper` or `cassandra` or `kafka`) |
| `pdflatex: command not found` | Install the TeX Live packages listed in Section 4 |
| `JAVA_HOME not set` (PySpark) | `export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64` |
