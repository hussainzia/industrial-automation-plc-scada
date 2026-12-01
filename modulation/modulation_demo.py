#!/usr/bin/env python3
"""
Plots the modulation types from notes/05_Modulation_PWM_VFD.md:
PWM, sinusoidal PWM (as used in a VFD), AM, FM, and FSK as used by HART.

    pip install numpy matplotlib
    python3 modulation_demo.py          -> modulation_waveforms.png
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def pwm(duty, freq, t):
    """Square wave with the given duty cycle (0..1)."""
    return ((t * freq) % 1.0 < duty).astype(float)


def spwm(t, f_ref=50, f_carrier=1000, m=0.8):
    """Sinusoidal PWM: compare a sine reference with a triangle carrier."""
    ref = m * np.sin(2 * np.pi * f_ref * t)
    carrier = 2 * np.abs(2 * ((t * f_carrier) % 1.0) - 1) - 1    # triangle -1..1
    return ref, carrier, np.where(ref > carrier, 1.0, -1.0)


def am(t, fc=200, fm=10, m=0.6):
    return (1 + m * np.sin(2 * np.pi * fm * t)) * np.sin(2 * np.pi * fc * t)


def fm(t, fc=100, fm_=5, beta=8):
    return np.sin(2 * np.pi * fc * t + beta * np.sin(2 * np.pi * fm_ * t))


def hart_fsk(bits, baud=1200, fs=96000):
    """Bell 202 FSK as used by HART: 1 = 1200 Hz, 0 = 2200 Hz, phase-continuous."""
    samples = int(fs / baud)
    freqs = np.repeat([1200 if b else 2200 for b in bits], samples)
    phase = 2 * np.pi * np.cumsum(freqs) / fs
    t = np.arange(len(freqs)) / fs
    return t, 0.5 * np.sin(phase)      # HART is about 0.5 mA peak on the 4-20 mA loop


def main(out="modulation_waveforms.png"):
    fig, ax = plt.subplots(5, 1, figsize=(11, 13))

    t = np.linspace(0, 0.004, 4000)
    for i, d in enumerate((0.2, 0.5, 0.8)):
        ax[0].plot(t * 1000, pwm(d, 1000, t) + i * 1.5, label=f"duty {int(d * 100)} %  (avg {d * 24:.1f} V of 24 V)")
    ax[0].set_title("PWM - the duty cycle sets the average voltage")
    ax[0].set_ylim(-0.3, 6.0)
    ax[0].set_xlabel("ms"); ax[0].set_yticks([]); ax[0].legend(loc="upper right", fontsize=8, ncol=3)

    t = np.linspace(0, 0.02, 20000)
    ref, car, out_v = spwm(t)
    ax[1].plot(t * 1000, car, color="0.75", lw=0.6, label="triangle carrier 1 kHz")
    ax[1].plot(t * 1000, ref, "r", label="50 Hz sine reference")
    ax[1].plot(t * 1000, out_v * 0.25 - 1.6, "b", lw=0.6, label="inverter leg output (PWM)")
    ax[1].set_title("Sinusoidal PWM in a VFD inverter (one 50 Hz cycle)")
    ax[1].set_ylim(-1.9, 2.0)
    ax[1].set_xlabel("ms"); ax[1].set_yticks([]); ax[1].legend(loc="upper right", fontsize=8, ncol=3)

    t = np.linspace(0, 0.2, 8000)
    ax[2].plot(t * 1000, am(t), lw=0.7)
    ax[2].plot(t * 1000, 1 + 0.6 * np.sin(2 * np.pi * 10 * t), "r--", lw=1, label="message (envelope)")
    ax[2].set_title("AM - amplitude follows the message"); ax[2].set_xlabel("ms"); ax[2].legend(fontsize=8)

    ax[3].plot(t * 1000, fm(t), lw=0.7)
    ax[3].set_title("FM - frequency follows the message"); ax[3].set_xlabel("ms")

    bits = [1, 0, 1, 1, 0, 0, 1, 0]
    t, s = hart_fsk(bits)
    ax[4].plot(t * 1000, s, lw=0.8)
    for i, b in enumerate(bits):
        ax[4].text((i + 0.5) / 1200 * 1000, 0.62, str(b), ha="center", fontsize=11, fontweight="bold")
    ax[4].set_ylim(-0.7, 0.8)
    ax[4].set_title("FSK as used by HART: '1' = 1200 Hz, '0' = 2200 Hz (Bell 202, 1200 bit/s)")
    ax[4].set_xlabel("ms"); ax[4].set_ylabel("mA on loop")

    fig.tight_layout()
    fig.savefig(out, dpi=110)
    print("saved", out)


if __name__ == "__main__":
    main()
