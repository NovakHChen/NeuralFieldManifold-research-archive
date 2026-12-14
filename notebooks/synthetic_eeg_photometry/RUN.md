# Synthetic EEG and photometry

The source notebook is [synthetic_eeg_photometry.ipynb](docs/tutorials/synthetic_eeg_photometry.ipynb). The executed [full](results/synthetic_eeg_photometry/full/executed.ipynb) and [smoke](results/synthetic_eeg_photometry/smoke/executed.ipynb) notebooks include their original outputs. The companion [reproduction script](reproductions/synthetic_eeg_photometry.py) and matching package source are included.

To rerun, start from this directory in a fresh Python 3.10 or newer environment and install the notebook dependencies.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e '.[tutorials]' jupyterlab
    NFM_SMOKE=1 jupyter lab

Open the source notebook and select the Python kernel from this environment. Start Jupyter without the NFM_SMOKE assignment for the full run. The notebook writes to the corresponding directory under results/synthetic_eeg_photometry. Run in a separate copy if you want to keep the saved results as they are.
