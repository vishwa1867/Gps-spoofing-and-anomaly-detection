


import numpy as np
from collections import deque


class KalmanFilter1D:
    """
    Simple 1D constant-velocity Kalman filter:

    x_k   = [pos; vel]
    x_k+1 = F x_k + w_k
    z_k   = H x_k + v_k    (GPS position)
    """

    def __init__(self, dt, process_var, meas_var):
        """
        dt          : time step (s)
        process_var : process noise variance (m^2/s^4 approx)
        meas_var    : GPS measurement variance (m^2)
        """
        self.dt = dt

        # State transition
        self.F = np.array([[1.0, dt],
                           [0.0, 1.0]])

        # Process noise covariance Q (very simple form)
        q = process_var
        self.Q = np.array([[q*dt**4/4, q*dt**3/2],
                           [q*dt**3/2, q*dt**2]])

        # Measurement matrix: we measure position only
        self.H = np.array([[1.0, 0.0]])

        # Measurement noise covariance
        self.R = np.array([[meas_var]])

        # Initial state and covariance
        self.x = np.array([[0.0],
                           [5.0]])  # start at pos=0, vel=5 m/s
        self.P = np.eye(2) * 10.0

    def predict(self):
        """Time update (prediction)."""
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q

    def update(self, z):
        """
        Measurement update with GPS position z (scalar).
        Returns innovation (residual) and its covariance.
        """
        z = np.array([[z]])  # ensure column vector

        # Innovation
        y = z - (self.H @ self.x)              # residual
        S = self.H @ self.P @ self.H.T + self.R  # innovation covariance
        K = self.P @ self.H.T @ np.linalg.inv(S)  # Kalman gain

        # State update
        self.x = self.x + K @ y
        self.P = (np.eye(2) - K @ self.H) @ self.P

        return y, S


class InnovationSpoofDetector:
    """
    Spoofing detector using the innovation (residual) of a Kalman filter.

    Uses normalized innovation squared (NIS):
      nis = y^T S^{-1} y   (scalar, since 1D measurement)

    If nis is often larger than expected, GPS is likely spoofed.
    """

    def __init__(
        self,
        nis_threshold=9.21,       # approx chi-square(1) 99% quantile
        window_size=30,
        bad_fraction_to_trigger=0.5,
        min_samples_before_decision=10,
    ):
        self.nis_threshold = nis_threshold
        self.window_size = window_size
        self.bad_fraction_to_trigger = bad_fraction_to_trigger
        self.min_samples_before_decision = min_samples_before_decision

        self.nis_values = deque(maxlen=window_size)

    def update(self, innovation, S):
        """
        innovation: y (1x1 array)
        S        : innovation covariance (1x1 array)

        Returns:
          spoofing (bool), nis (float), bad_fraction (float)
        """
        # Normalized innovation squared (scalar)
        nis = float(innovation.T @ np.linalg.inv(S) @ innovation)
        self.nis_values.append(nis)

        spoofing = False
        bad_fraction = 0.0

        if len(self.nis_values) >= self.min_samples_before_decision:
            nis_arr = np.array(self.nis_values)
            bad = nis_arr > self.nis_threshold
            bad_fraction = float(np.mean(bad))

            if bad_fraction >= self.bad_fraction_to_trigger:
                spoofing = True

        return spoofing, nis, bad_fraction


def simulate_and_detect():
    dt = 0.1  # 10 Hz
    kf = KalmanFilter1D(
        dt=dt,
        process_var=0.5,   # tune as needed
        meas_var=4.0       # GPS std dev ~2 m -> var=4
    )

    detector = InnovationSpoofDetector(
        nis_threshold=9.21,        # 99% chi-square(1)
        window_size=30,
        bad_fraction_to_trigger=0.5,
        min_samples_before_decision=10,
    )

    rng = np.random.default_rng(0)
    num_steps = 150
    spoof_start = 60
    spoof_end = 110

    true_pos = 0.0
    true_vel = 5.0

    for k in range(num_steps):
        t = k * dt

        # True motion
        true_pos += true_vel * dt

        # Predict step (IMU-based propagation)
        kf.predict()

        # Generate GPS measurement (normal or spoofed)
        if k < spoof_start or k > spoof_end:
            phase = "NORMAL"
            gps_meas = true_pos + rng.normal(0.0, 2.0)  # ~2 m noise
        else:
            phase = "SPOOFED"
            # Attacker forces GPS to an offset track
            spoof_offset = 50.0    # 50 m bias
            gps_meas = (true_pos + spoof_offset +
                        rng.normal(0.0, 2.0))

        # KF update and innovation
        y, S = kf.update(gps_meas)

        # Spoofing detection based on innovation
        spoofing, nis, bad_frac = detector.update(y, S)

        print(
            f"k={k:3d}, t={t:5.2f}, phase={phase:7s}, "
            f"gps_meas={gps_meas:7.2f}, "
            f"pos_est={kf.x[0,0]:7.2f}, "
            f"innovation={y[0,0]:7.2f}, "
            f"nis={nis:6.2f}, bad_frac={bad_frac:4.2f}, "
            f"spoofing={spoofing}"
        )

        if spoofing:
            print("      >>> KALMAN FILTER: POSSIBLE FAKE GPS (SPOOFING) DETECTED <<<\n")


if __name__ == "__main__":
    simulate_and_detect()