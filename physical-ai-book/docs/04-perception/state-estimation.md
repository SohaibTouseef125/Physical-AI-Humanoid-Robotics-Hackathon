---
sidebar_position: 3
---

# State Estimation for Humanoid Robots

## Introduction to State Estimation

State estimation is fundamental to humanoid robotics, as robots must continuously estimate their state (position, velocity, orientation, etc.) to maintain balance, navigate, and interact with the environment. Unlike fixed-base robots, humanoid robots operate in dynamic environments with multiple sensors that must be fused to obtain accurate state estimates.

## Mathematical Foundations

### State Space Representation

The state estimation problem is formulated as:
$$
 \mathbf{x}_{k} = f(\mathbf{x}_{k-1}, \mathbf{u}_{k-1}) + \mathbf{w}_{k-1} 
$$
$$
 \mathbf{z}_{k} = h(\mathbf{x}_{k}) + \mathbf{v}_{k} 
$$

Where $\mathbf{x}$ is the state vector, $\mathbf{u}$ is the control input, $\mathbf{z}$ is the measurement vector, and $\mathbf{w}$, $\mathbf{v}$ are process and measurement noise respectively.

### State Vector Components

For a humanoid robot, the state typically includes:
$$
 \mathbf{x} = [\mathbf{p}_{CoM}, \mathbf{v}_{CoM}, \mathbf{R}, \boldsymbol{\omega}, \mathbf{q}, \dot{\mathbf{q}}]^T 
$$

Where:
- $\mathbf{p}_{CoM}$: Center of Mass position
- $\mathbf{v}_{CoM}$: Center of Mass velocity
- $\mathbf{R}$: Orientation (rotation matrix or quaternion)
- $\boldsymbol{\omega}$: Angular velocity
- $\mathbf{q}$: Joint positions
- $\dot{\mathbf{q}}$: Joint velocities

## Kalman Filtering

### Linear Kalman Filter

For linear systems, the Kalman filter provides optimal state estimates:

#### Prediction Step
$$
 \hat{\mathbf{x}}_{k|k-1} = \mathbf{F}_{k-1}\hat{\mathbf{x}}_{k-1|k-1} + \mathbf{B}_{k-1}\mathbf{u}_{k-1} 
$$
$$
 \mathbf{P}_{k|k-1} = \mathbf{F}_{k-1}\mathbf{P}_{k-1|k-1}\mathbf{F}_{k-1}^T + \mathbf{Q}_{k-1} 
$$

#### Update Step
$$
 \mathbf{K}_k = \mathbf{P}_{k|k-1}\mathbf{H}_k^T(\mathbf{H}_k\mathbf{P}_{k|k-1}\mathbf{H}_k^T + \mathbf{R}_k)^{-1} 
$$
$$
 \hat{\mathbf{x}}_{k|k} = \hat{\mathbf{x}}_{k|k-1} + \mathbf{K}_k(\mathbf{z}_k - \mathbf{H}_k\hat{\mathbf{x}}_{k|k-1}) 
$$
$$
 \mathbf{P}_{k|k} = (\mathbf{I} - \mathbf{K}_k\mathbf{H}_k)\mathbf{P}_{k|k-1} 
$$

### Extended Kalman Filter (EKF)

For nonlinear systems, linearize around current estimate:
$$
 \mathbf{F}_k = \frac{\partial f}{\partial \mathbf{x}}\bigg|_{\hat{\mathbf{x}}_{k-1|k-1}, \mathbf{u}_{k-1}} 
$$
$$
 \mathbf{H}_k = \frac{\partial h}{\partial \mathbf{x}}\bigg|_{\hat{\mathbf{x}}_{k|k-1}} 
$$

### Unscented Kalman Filter (UKF)

Use sigma points to capture nonlinearities:
$$
 \chi_k^{(i)} = \hat{\mathbf{x}}_{k-1|k-1} + (\sqrt{(n+\lambda)\mathbf{P}_{k-1|k-1}})^{(i)} 
$$

Where $(\sqrt{\cdot})^{(i)}$ represents the $i$-th column of the matrix square root.

## Particle Filtering

### Sequential Importance Sampling

Use a set of particles to represent the posterior distribution:
$$
 \mathbf{x}_k^{(i)} \sim p(\mathbf{x}_k|\mathbf{x}_{k-1}^{(i)}, \mathbf{u}_{k-1}) 
$$

### Weight Update

Update particle weights based on measurements:
$$
 w_k^{(i)} \propto w_{k-1}^{(i)} p(\mathbf{z}_k|\mathbf{x}_k^{(i)}) 
$$

### Resampling

Resample particles to avoid degeneracy:
$$
 N_{eff} = \frac{1}{\sum_{i=1}^N (w_k^{(i)})^2} 
$$

## Sensor Fusion

### Inertial Measurement Units (IMUs)

IMUs provide orientation and acceleration:
$$
 \mathbf{a}_{meas} = \mathbf{R}^T(\mathbf{g} + \mathbf{a}_{body}) 
$$
$$
 \boldsymbol{\omega}_{meas} = \boldsymbol{\omega}_{body} 
$$

### Kinematic Constraints

Use kinematic constraints for state estimation:
$$
 \mathbf{h}(\mathbf{x}) = \mathbf{0} 
$$

For feet in contact with ground:
$$
 \mathbf{p}_{foot} = [x, y, 0]^T 
$$

### Force/Torque Sensors

Measure ground reaction forces for state estimation:
$$
 \mathbf{f}_{contact} = \text{measurement}(\text{force/torque sensors}) 
$$

## Humanoid-Specific State Estimation

### Floating Base Estimation

For a floating-base humanoid:
$$
 \mathbf{x}_{base} = [\mathbf{p}_{base}, \mathbf{R}_{base}, \mathbf{v}_{base}, \boldsymbol{\omega}_{base}]^T 
$$

### Kinematic State Estimation

Estimate joint states from encoder measurements:
$$
 \hat{\mathbf{q}} = \text{encoder measurements} 
$$
$$
 \hat{\dot{\mathbf{q}}} = \text{filtered velocity from encoders} 
$$

### Center of Mass Estimation

Estimate CoM position and velocity:
$$
 \mathbf{p}_{CoM} = \frac{1}{M}\sum_{i=1}^{n} m_i \mathbf{p}_i 
$$
$$
 \mathbf{v}_{CoM} = \frac{1}{M}\sum_{i=1}^{n} m_i \mathbf{v}_i 
$$

## Contact Detection and Estimation

### Contact State Estimation

Estimate which parts are in contact:
$$
 c_i = \begin{cases} 1 & \text{if contact at link } i \\ 0 & \text{otherwise} \end{cases} 
$$

### Contact Point Estimation

Estimate contact locations and forces:
$$
 \mathbf{p}_{contact} = f(\text{force/torque measurements}) 
$$
$$
 \mathbf{f}_{contact} = g(\text{force/torque measurements}) 
$$

## Zero Moment Point (ZMP) Estimation

### ZMP Calculation

Compute ZMP from estimated state:
$$
 x_{ZMP} = x_{CoM} - \frac{z_{CoM}}{g} \ddot{x}_{CoM} - \frac{1}{mg} \tau_{CoM,y} 
$$
$$
 y_{ZMP} = y_{CoM} - \frac{z_{CoM}}{g} \ddot{y}_{CoM} + \frac{1}{mg} \tau_{CoM,x} 
$$

### ZMP Estimation from Force Sensors

Estimate ZMP from foot force sensors:
$$
 x_{ZMP} = \frac{-M_{y,sensors}}{F_{z,sensors}} 
$$
$$
 y_{ZMP} = \frac{M_{x,sensors}}{F_{z,sensors}} 
$$

## Advanced Estimation Techniques

### Observers for Humanoid Systems

#### Complementary Filters

Combine different sensor modalities:
$$
 \hat{\mathbf{x}}_{filtered} = \alpha \hat{\mathbf{x}}_{slow} + (1-\alpha) \hat{\mathbf{x}}_{fast} 
$$

#### Sliding Mode Observers

Robust estimation in presence of uncertainties:
$$
 \dot{\hat{\mathbf{x}}} = \mathbf{A}\hat{\mathbf{x}} + \mathbf{B}\mathbf{u} + \mathbf{L}(\mathbf{z} - \hat{\mathbf{z}}) + \mathbf{K} \text{sign}(\mathbf{z} - \hat{\mathbf{z}}) 
$$

### Machine Learning Approaches

#### Learning-Based State Estimation

Use neural networks to learn state estimation:
$$
 \hat{\mathbf{x}} = f_{NN}(\mathbf{z}_{1:k}, \mathbf{u}_{1:k}) 
$$

#### KalmanNet

Combine Kalman filtering with neural networks:
$$
 \hat{\mathbf{x}}_k = \text{KalmanNet}(\mathbf{z}_k, \mathbf{u}_k, \hat{\mathbf{x}}_{k-1}, \mathbf{P}_{k-1}) 
$$

## Balance-Related State Estimation

### Capture Point Estimation

Estimate capture point for balance control:
$$
 \mathbf{p}_{capture} = \mathbf{p}_{CoM} + \sqrt{\frac{z_{CoM}}{g}} \mathbf{v}_{CoM} 
$$

### Divergent Component of Motion (DCM)

Estimate DCM for dynamic balance:
$$
 \boldsymbol{\xi} = \mathbf{p}_{CoM} + \frac{1}{\omega} \mathbf{v}_{CoM} 
$$

## Multi-Sensor Integration

### Sensor Fusion Architectures

#### Centralized Fusion

All sensors processed in a single estimator:
$$
 \mathbf{z}_{combined} = [\mathbf{z}_1^T, \mathbf{z}_2^T, \ldots, \mathbf{z}_n^T]^T 
$$

#### Decentralized Fusion

Separate estimators with information sharing:
$$
 \mathbf{P}_i^{-1} = \sum_j \mathbf{P}_{ij}^{-1} 
$$
$$
 \hat{\mathbf{x}}_i = \mathbf{P}_i \sum_j \mathbf{P}_{ij}^{-1} \hat{\mathbf{x}}_{ij} 
$$

#### Covariance Intersection

Combine estimates without cross-correlation knowledge:
$$
 \mathbf{P}^{-1} = \omega \mathbf{P}_1^{-1} + (1-\omega) \mathbf{P}_2^{-1} 
$$
$$
 \hat{\mathbf{x}} = \mathbf{P}(\omega \mathbf{P}_1^{-1}\hat{\mathbf{x}}_1 + (1-\omega) \mathbf{P}_2^{-1}\hat{\mathbf{x}}_2) 
$$

## Real-Time Implementation

### Computational Efficiency

#### Model Simplification

Use simplified models for real-time estimation:
- **Reduced Order Models**: Lower-dimensional state space
- **Linearization**: Linear models for fast computation
- **Pre-computation**: Compute constants offline

#### Parallel Processing

Distribute computation across multiple cores:
$$
 \text{Estimator}_i: \text{process sensor } i 
$$
$$
 \text{Fusion}: \text{combine estimates} 
$$

### Numerical Stability

#### Covariance Matrix Maintenance

Ensure covariance matrices remain positive definite:
$$
 \mathbf{P} = \mathbf{U}\mathbf{D}\mathbf{U}^T 
$$
$$
 \text{if } D_{ii} < \epsilon, \text{ then } D_{ii} = \epsilon 
$$

#### Quaternion Normalization

Maintain quaternion normalization:
$$
 \mathbf{q}_{normalized} = \frac{\mathbf{q}}{||\mathbf{q}||} 
$$

## Handling Sensor Failures

### Fault Detection and Isolation

#### Residual-Based Detection

Monitor measurement residuals:
$$
 \mathbf{r}_k = \mathbf{z}_k - h(\hat{\mathbf{x}}_{k|k-1}) 
$$
$$
 \text{Fault} = \begin{cases} 1 & \text{if } ||\mathbf{r}_k|| > \theta_{fault} \\ 0 & \text{otherwise} \end{cases} 
$$

#### Adaptive Filtering

Adjust filter parameters when faults are detected:
$$
 \mathbf{R}_{adapted} = \mathbf{R}_{normal} + \Delta \mathbf{R} \cdot \text{fault\_indicator} 
$$

### Sensor Degradation Handling

#### Graceful Degradation

Maintain functionality with reduced sensors:
$$
 \text{Performance} = f(\text{available sensors}) 
$$

#### Backup Estimation

Use alternative methods when primary sensors fail:
$$
 \hat{\mathbf{x}}_{backup} = f(\text{remaining sensors}) 
$$

## Integration with Control Systems

### State Feedback Control

Use estimated states for control:
$$
 \mathbf{u} = \mathbf{K}(\mathbf{x}_{ref} - \hat{\mathbf{x}}) 
$$

### Observer-Based Control

Separate observer and controller design:
$$
 \dot{\hat{\mathbf{x}}} = \mathbf{A}\hat{\mathbf{x}} + \mathbf{B}\mathbf{u} + \mathbf{L}(\mathbf{y} - \mathbf{C}\hat{\mathbf{x}}) 
$$
$$
 \mathbf{u} = -\mathbf{K}\hat{\mathbf{x}} 
$$

## Performance Evaluation

### Estimation Accuracy Metrics

#### Root Mean Square Error (RMSE)

$$
 \text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^{N}(\mathbf{x}_{true,i} - \hat{\mathbf{x}}_i)^2} 
$$

#### Mean Absolute Error (MAE)

$$
 \text{MAE} = \frac{1}{N}\sum_{i=1}^{N}|\mathbf{x}_{true,i} - \hat{\mathbf{x}}_i| 
$$

### Consistency Metrics

#### Normalized Estimation Error Squared (NEES)

$$
 \text{NEES}_k = (\mathbf{x}_{true,k} - \hat{\mathbf{x}}_{k|k})^T \mathbf{P}_{k|k}^{-1} (\mathbf{x}_{true,k} - \hat{\mathbf{x}}_{k|k}) 
$$

#### Normalized Innovation Squared (NIS)

$$
 \text{NIS}_k = \mathbf{r}_k^T \mathbf{S}_k^{-1} \mathbf{r}_k 
$$

Where $\mathbf{S}_k = \mathbf{H}_k \mathbf{P}_{k|k-1} \mathbf{H}_k^T + \mathbf{R}_k$.

## Learning Objectives

After studying this chapter, you should be able to:
- Implement Kalman filtering and other state estimation techniques for humanoid robots
- Fuse multiple sensor modalities for accurate state estimation
- Design state estimators that handle contact and balance constraints
- Evaluate the performance of state estimation systems

## References

1. Thrun, S., Burgard, W., & Fox, D. (2005). *Probabilistic Robotics*. MIT Press.
2. Maybeck, P. S. (1995). *Stochastic Models, Estimation, and Control*. Academic Press.
3. Welch, G., & Bishop, G. (2006). An introduction to the Kalman filter. *University of North Carolina at Chapel Hill*, 7(27997), 1-16.
4. Kuipers, E. R., & Stramigioli, S. (2013). Globally stable IMU orientation estimation with application to humanoid robots. *IEEE Transactions on Robotics*, 29(3), 721-732.