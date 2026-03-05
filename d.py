import numpy as np
from collections import deque
from dataclasses import dataclass

@dataclass
class DetectorConfig:
    # Max allowed GPS–IMU velocity mismatch (m/s) before we call it suspicious
    vel_diff_threshold_mps: float = 3.0
    # Number of recent samples to examine
    window_size: int = 30
    # Fraction of samples in the window that must be "bad" to trigger spoofing
    bad_fraction_to_trigger: float = 0.6
    # Optional: require a minimum number of samples before we trust the decision
    min_samples_before_decision: int = 10


class GPSSpoofDetector:
    """
    Lightweight GPS spoofing detector based on velocity consistency
    between GPS-derived velocity and IMU-derived velocity.
    """
    def __init__(self, config: DetectorConfig):
        self.cfg = config
        self.vel_diffs = deque(maxlen=config.window_size)
        self._last_alert = False

    def update(self, gps_vel_mps, imu_vel_mps):
        """
        Update the detector with one new sample.

        Parameters
        ----------
        gps_vel_mps : array-like of length 3
            GPS-derived velocity [vx, vy, vz] in m/s.
        imu_vel_mps : array-like of length 3
            IMU-derived velocity [vx, vy, vz] in m/s.

        Returns
        -------
        status : dict
            {
              'spoofing': bool,
              'vel_diff_norm': float,
              'bad_fraction': float
            }
        """
        gps_v = np.asarray(gps_vel_mps, dtype=float)
        imu_v = np.asarray(imu_vel_mps, dtype=float)

        # Norm of the difference between GPS and IMU velocities
        vel_diff_norm = float(np.linalg.norm(gps_v - imu_v))
        self.vel_diffs.append(vel_diff_norm)

        # Default outputs
        spoofing = False
        bad_fraction = 0.0

        if len(self.vel_diffs) >= self.cfg.min_samples_before_decision:
            diffs = np.array(self.vel_diffs)
            bad = diffs > self.cfg.vel_diff_threshold_mps
            bad_fraction = float(np.mean(bad))

            if bad_fraction >= self.cfg.bad_fraction_to_trigger:
                spoofing = True

        self._last_alert = spoofing

        return {
            "spoofing": spoofing,
            "vel_diff_norm": vel_diff_norm,
            "bad_fraction": bad_fraction,
        }

    @property
    def last_alert(self):
        """Return the last spoofing decision (bool)."""
        return self._last_alert


# ---------------------------------------------------------------------
# Example usage / simple test harness
# Replace the simulated data with your real GPS/IMU streams.
# ---------------------------------------------------------------------
if __name__ == "__main__":
    import random
    cfg = DetectorConfig(
        vel_diff_threshold_mps=3.0,
        window_size=30,
        bad_fraction_to_trigger=0.6,
        min_samples_before_decision=10,
    )
    detector = GPSSpoofDetector(cfg)

    # Simulate 100 time steps
    spoof_start_step = 50

    for step in range(100):
        # "True" underlying velocity (m/s)
        true_vel = np.array([5.0, 0.0, 0.0])

        # IMU velocity ~ true velocity + small noise
        imu_noise = np.random.normal(0.0, 0.3, size=3)
        imu_vel = true_vel + imu_noise

        if step < spoof_start_step:
            # Before spoofing: GPS ~ true velocity + small noise
            gps_noise = np.random.normal(0.0, 0.5, size=3)
            gps_vel = true_vel + gps_noise
        else:
            # After spoofing: attacker forces GPS to a very different velocity
            spoof_offset = np.array([15.0, -10.0, 0.0])
            gps_noise = np.random.normal(0.0, 0.5, size=3)
            gps_vel = true_vel + spoof_offset + gps_noise

        status = detector.update(gps_vel, imu_vel)

        print(
            f"step={step:3d}, "
            f"vel_diff={status['vel_diff_norm']:.2f} m/s, "
            f"bad_frac={status['bad_fraction']:.2f}, "
            f"spoofing={status['spoofing']}"
        )

        # This is where you would trigger protective action:
        # if status["spoofing"]:
        #     engage_failsafe_mode()