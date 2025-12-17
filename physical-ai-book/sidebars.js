/**
 * Sidebar for Physical AI & Humanoid Robotics textbook
 */

// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    // {
    //   type: 'category',
    //   label: 'Introduction',
    //   items: [
    //     'intro',
    //     'introduction/overview',
    //     'introduction/target-audience',
    //     'introduction/interactive-components',
    //     'introduction/physical-ai',
    //   ],
    //   collapsed: false,
    // },
    // {
    //   type: 'category',
    //   label: 'Physical AI Fundamentals',
    //   items: [
    //     'physical-ai-principles/introduction',
    //     'physical-ai-principles/embodied-intelligence',
    //     'physical-ai-principles/physics-engines',
    //     'physical-ai-principles/simulation-methods',
    //     'physical-ai-principles/learning-from-physics',
    //   ],
    //   collapsed: false,
    // },
    {
      type: 'category',
      label: 'Humanoid Robotics',
      items: [
        'humanoid-design/actuation',
        'humanoid-design/biomechanics',
        'humanoid-design/control-systems',
        'humanoid-design/dynamics',
        'humanoid-design/kinematics',
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'AI & Control Systems',
      items: [
        'ai-control/balance-control',
        'ai-control/locomotion',
        'ai-control/manipulation',
        'ai-control/motion-planning',
        'ai-control/reinforcement-learning',
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Perception & Sensing',
      items: [
        'perception/environment-modeling',
        'perception/state-estimation',
        'perception/tactile-sensing',
        'perception/vision-systems',
      ],
      collapsed: false,
    },
    // {
    //   type: 'category',
    //   label: 'Simulation & Development',
    //   items: [
    //     'simulation/isaac-sim',
    //     'ros-2/intro-to-ros',
    //     'digital-twin/urdf-modeling',
    //     'digital-twin/gazebo-simulation',
    //     'simulation/evaluation-methods',
    //     'isaac-sim/intro-isaac-sim',
    //     'isaac-sim/importing-robot',
    //     'isaac-sim/isaac-ros-vslam',
    //     'isaac-sim/nav2-for-humanoids',
    //   ],
    //   collapsed: false,
    // },
    // {
    //   type: 'category',
    //   label: 'Applications & Case Studies',
    //   items: [
    //     'applications/assistive-robotics',
    //     'applications/industrial-humanoids',
    //     'applications/research-platforms',
    //     'applications/ethics-considerations',
    //   ],
    //   collapsed: false,
    // },
    // {
    //   type: 'category',
    //   label: 'Future Directions',
    //   items: [
    //     'future/challenges',
    //     'future/opportunities',
    //     'future/trends',
    //   ],
    //   collapsed: false,
    // },
    {
      type: 'category',
      label: 'Appendices',
      items: [
        'appendix/software-installation',
        'appendix/hardware-setup',
        'appendix/validation-checklist',
      ],
      collapsed: true,
    },
    'conclusion',
    'vla/whisper-integration',
    'vla/llm-task-planning',
    'vla/vla-capstone',
  ],
};

export default sidebars;
