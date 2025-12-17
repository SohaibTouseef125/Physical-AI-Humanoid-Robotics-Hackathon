---
sidebar_position: 2
---

# Locomotion Control in Humanoid Robots

## Introduction to Humanoid Locomotion

Locomotion control in humanoid robots represents one of the most challenging aspects of robotics engineering. Unlike wheeled or tracked vehicles, humanoid robots must achieve locomotion through dynamic balance and coordinated multi-joint movements that mimic human gait patterns while maintaining stability.

## Gait Fundamentals

### Human Gait Analysis

Human walking involves several distinct phases:

#### Stance Phase (60% of gait cycle)
- **Heel Strike**: Initial contact with ground
- **Foot Flat**: Entire foot contacts ground
- **Mid Stance**: Single limb support
- **Heel Off**: Beginning of push-off
- **Toe Off**: End of stance phase

#### Swing Phase (40% of gait cycle)
- **Initial Swing**: Acceleration of limb
- **Mid Swing**: Limb advancement
- **Terminal Swing**: Deceleration and preparation for contact

### Key Biomechanical Features

Human gait exhibits several key features:
- **Double Support**: Brief period with both feet on ground
- **Single Support**: Unstable but efficient single-limb support
- **Energy Recovery**: Pendulum-like exchange of potential/kinetic energy
- **Ground Reaction Forces**: Characteristic force patterns during gait

## Dynamic Balance Principles

### Zero Moment Point (ZMP)

The ZMP is a critical concept for humanoid locomotion stability:

$$
ZMP_x = x_{CoM} - \frac{z_{CoM}}{g} \ddot{x}_{CoM}
$$

For stable walking, the ZMP must remain within the support polygon defined by the feet.

### Capture Point

The capture point indicates where to step to stop motion:

$$
 x_{capture} = x_{CoM} + \sqrt{\frac{z_{CoM}}{g}} \dot{x}_{CoM} 
$$

### Divergent Component of Motion (DCM)

The DCM represents the unstable component of bipedal dynamics:

$$
 \xi = x_{CoM} + \frac{1}{\omega} \dot{x}_{CoM} 
$$

Where $\omega = \sqrt{g/z_{CoM}}$.

## Walking Pattern Generation

### Inverted Pendulum Models

#### Linear Inverted Pendulum Mode (LIPM)

The LIPM simplifies walking to a point-mass model:

$$
 \ddot{x} = \omega^2 (x - x_{ZMP}) 
$$

Solution for ZMP trajectory:
$$
 x_{ZMP}(t) = x_d + (x_0 - x_d)e^{-\omega t} + (\dot{x}_0/\omega)e^{-\omega t} 
$$

#### Enhanced Inverted Pendulum Mode (EIPM)

EIPM incorporates vertical center of mass motion:

$$
 \ddot{x} = \frac{g}{z(t)}(x - x_{ZMP}) 
$$

### Preview Control Approach

Preview control uses future reference trajectories to compute optimal control:

$$
 u(k) = Kx(k) + \sum_{j=1}^{N} F_j r(k+j) 
$$

Where $r(k+j)$ is the previewed reference and $K$, $F_j$ are gain matrices.

### Footstep Planning

#### Stable Region Method

Compute stable landing positions based on current state:

1. Calculate current capture point
2. Plan footstep within stable region
3. Ensure step timing allows for stabilization

#### Model Predictive Control (MPC)

MPC solves finite-horizon optimization problems:

$$
 \min_{U} \sum_{k=0}^{N-1} \|x_k - x_{ref,k}\|_Q^2 + \|u_k\|_R^2 
$$
$$
 \text{subject to: } x_{k+1} = Ax_k + Bu_k, \quad x_0 = x_{current} 
$$

## Control Strategies

### Joint Space Control

Direct joint control using feedback:

$$
 \tau = K_p(q_d - q) + K_d(\dot{q}_d - \dot{q}) + K_i \int (q_d - q) dt 
$$

### Operational Space Control

Control in task space while managing redundancy:

$$
 \tau = J^T F_{task} + (I - J^T J^{\#T}) \tau_{null} 
$$

### Whole-Body Control

#### Hierarchical Task Prioritization

Prioritize tasks by importance:

1. **Balance Maintenance**: Primary task
2. **Foot Placement**: Secondary task
3. **Joint Limits**: Constraint
4. **Energy Efficiency**: Optimization

#### Optimization-Based Control

Formulate control as optimization problem:

$$
 \min_{\dot{q}} \|J\dot{q} - \dot{x}_{des}\|_{W_1}^2 + \|\dot{q}|_{W_2}^2 
$$
$$
 \text{subject to: } A\dot{q} \leq b 
$$

## Bipedal Walking Algorithms

### Walking State Machine

Walking control as state machine transitions:

```
Standing -> Single Support (Left) -> Double Support -> Single Support (Right) -> ...
```

Each state has specific control objectives and transition conditions.

### Phase-Based Control

#### Single Support Control

During single support, control the stance leg while swinging the other:

- Maintain ZMP within stance foot
- Control swing foot trajectory
- Regulate trunk orientation

#### Double Support Control

During double support, prepare for transition:

- Transfer weight between feet
- Prepare next swing leg
- Maintain balance with both feet

### Walking Stabilization

#### Step Adjustment

Adjust step location based on stability:

$$
 x_{step} = x_{nominal} + K_{feedback}(x_{current} - x_{desired}) 
$$

#### Timing Adjustment

Adjust step timing based on phase error:

$$
 \Delta t_{step} = K_{phase}(t_{phase} - t_{nominal}) 
$$

## Advanced Locomotion Techniques

### Running and Dynamic Gait

#### Spring-Loaded Inverted Pendulum (SLIP)

The SLIP model for running:

$$
 m\ddot{x} = -mg + k(l_0 - l)\sin\theta 
$$
$$
 m\ddot{z} = k(l_0 - l)\cos\theta - mg 
$$

#### Running Controllers

- **Virtual Model Control**: Control virtual spring-damper system
- **Template and Anchor Points**: Simplified models for complex behaviors
- **Limit Cycle Control**: Stabilizing periodic orbits

### Multi-Contact Locomotion

#### Climbing and Stair Navigation

- **Hand Contact**: Using upper body for support
- **Multi-Step Planning**: Looking ahead multiple steps
- **Transition Management**: Smooth contact transitions

#### Rough Terrain Navigation

- **Foot Placement**: Selecting optimal contact points
- **Adaptive Compliance**: Adjusting to uneven surfaces
- **Perturbation Recovery**: Handling unexpected terrain features

## Learning-Based Approaches

### Reinforcement Learning

Learning walking policies through trial and error:

$$
 \pi^* = \arg\max_\pi \mathbb{E}\left[\sum_{t=0}^\infty \gamma^t r(s_t, a_t)\right] 
$$

#### Deep RL Approaches
- **Actor-Critic Methods**: Separate policy and value networks
- **Proximal Policy Optimization**: Stable policy gradient method
- **Soft Actor-Critic**: Maximum entropy approach

### Imitation Learning

Learning from human demonstrations:

$$
 \pi_\theta(a|s) \approx \pi_{expert}(a|s) 
$$

#### Behavioral Cloning
Direct mapping from states to actions:
$$
 \theta^* = \arg\min_\theta \sum_{(s,a) \in D} \ell(\pi_\theta(a|s), a) 
$$

#### Inverse Reinforcement Learning
Learning reward functions from demonstrations.

### Learning from Simulation

#### Domain Randomization

Training in randomized simulation environments:

$$
 \mathcal{P}_{sim}(\theta) \rightarrow \mathcal{P}_{real} 
$$

Where $\theta$ represents randomized parameters.

## Safety and Robustness

### Fall Prevention

#### Balance Recovery Strategies

- **Ankle Strategy**: Ankle adjustments for small perturbations
- **Hip Strategy**: Hip and trunk movements for larger perturbations
- **Stepping Strategy**: Taking recovery steps for large perturbations

#### Predictive Balance Control

Anticipate balance losses and act preemptively.

### Disturbance Rejection

#### External Push Recovery

Recovery from external disturbances:
- **Anticipatory Control**: Preparing for expected pushes
- **Reactive Control**: Responding to detected disturbances
- **Adaptive Control**: Adjusting to disturbance characteristics

#### Environmental Robustness

- **Terrain Adaptation**: Adjusting to surface properties
- **Foot Contact**: Handling partial and changing contacts
- **Obstacle Avoidance**: Preventing collisions during locomotion

## Implementation Considerations

### Real-Time Constraints

#### Control Frequency Requirements

- **Balance Control**: 100-500 Hz minimum
- **Trajectory Generation**: 10-100 Hz
- **High-Level Planning**: 1-10 Hz

#### Computational Efficiency

- **Model Simplification**: Use simplified models where possible
- **Predictive Control**: Pre-compute trajectories
- **Parallel Processing**: Distribute computation across cores

### Hardware Limitations

#### Actuator Constraints

- **Torque Limits**: Respect maximum output torques
- **Velocity Limits**: Consider maximum joint velocities
- **Power Limits**: Manage energy consumption

#### Sensor Constraints

- **Latency**: Account for sensor processing delays
- **Noise**: Filter noisy sensor measurements
- **Accuracy**: Use sensor fusion for better estimates

## Learning Objectives

After studying this chapter, you should be able to:
- Understand the biomechanical principles underlying human locomotion
- Implement dynamic balance control using ZMP and capture point concepts
- Design walking pattern generators using inverted pendulum models
- Apply advanced control strategies for robust humanoid locomotion

## References

1. Kajita, S., & Hirukawa, H. (1997). *Humanoid Robot*. Ohmsha.
2. Kajita, S., Kanehiro, F., Kaneko, K., Yokoi, K., & Hirukawa, H. (2001). The 3D linear inverted pendulum mode: A simple modeling for a biped walking pattern generation. *Proceedings 2001 IEEE/RSJ International Conference on Intelligent Robots and Systems*, 2, 239-246.
3. Pratt, J., & Walking, C. (2006). Capture point: A step toward humanoid push recovery. *Humanoids 2006-6th IEEE-RAS International Conference on Humanoid Robots*, 200-207.
4. Wight, D. L., Kubica, E. G., & Wang, D. W. (2008). Control of a walking bipedal robot using the preview-based online gait generation method. *ASME 2008 International Design Engineering Technical Conferences and Computers and Information in Engineering Conference*, 123-131.