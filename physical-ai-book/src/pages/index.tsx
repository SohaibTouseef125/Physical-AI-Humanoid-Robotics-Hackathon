import type { ReactNode } from "react";
import clsx from "clsx";
import Link from "@docusaurus/Link";
import useDocusaurusContext from "@docusaurus/useDocusaurusContext";
import Layout from "@theme/Layout";
import Heading from "@theme/Heading";

import styles from "./index.module.css";

function HomepageHeader() {
  const { siteConfig } = useDocusaurusContext();
  return (
    <header className={styles.heroBanner}>
      <div className={styles.heroGradient} />
      <div className="container">
        <div className={styles.heroContent}>
          {/* Left side - Book Cover */}
          <div className={styles.heroImageContainer}>
            <img
              src="img/img.webp"
              alt="Physical AI & Humanoid Robotics Book Cover"
              className={styles.heroBookCover}
            />
          </div>

          {/* Right side - Content */}
          <div className={styles.heroTextContent}>
            <div className={styles.heroLabel}>
              Physical AI & Humanoid Robotics
            </div>
            <Heading as="h1" className={styles.heroTitle}>
              From Digital Intelligence to
              <br />
              <span className={styles.heroTitleAccent}>
                Embodied Intelligence
              </span>
            </Heading>

            <div className={styles.heroBadges}>
              <span className={styles.badge}>
                <span className={styles.badgeIcon}>🤖</span>
                Humanoid Robotics
              </span>
              <span className={styles.badge}>
                <span className={styles.badgeIcon}>🧠</span>
                Physical AI
              </span>
              <span className={styles.badge}>
                <span className={styles.badgeIcon}>🔬</span>
                Simulation-Driven
              </span>
            </div>

            <div className={styles.heroButtons}>
              <Link
                className={clsx(
                  "button button--primary button--md",
                  styles.ctaButton
                )}
                to="/docs/preface"
              >
                <span className={styles.buttonContent}>
                  <span className={styles.buttonText}>Start Reading</span>
                  <span className={styles.buttonIcon}>→</span>
                </span>
              </Link>
              <Link
                className={clsx(
                  "button button--outline button--md",
                  styles.secondaryButton
                )}
                href="https://github.com/your-org/physical-ai-book"
                target="_blank"
                rel="noopener noreferrer"
              >
                <span className={styles.buttonContent}>
                  <span className={styles.buttonText}>View on GitHub</span>
                  <span className={styles.buttonIcon}>★</span>
                </span>
              </Link>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}

function ModuleCard({
  title,
  description,
  icon,
  link,
}: {
  title: string;
  description: string;
  icon: string;
  link: string;
}) {
  return (
    <div className={styles.moduleCard}>
      <div className={styles.moduleIcon}>{icon}</div>
      <h3 className={styles.moduleTitle}>{title}</h3>
      <p className={styles.moduleDescription}>{description}</p>
      <Link to={link} className={styles.moduleLink}>
        Explore Module →
      </Link>
    </div>
  );
}

function ModulesSection() {
  return (
    <section className={styles.modulesSection}>
      <div className="container">
        <div className={styles.sectionHeader}>
          <div className={styles.sectionLabel}>Core Modules</div>
          <Heading as="h2" className={styles.sectionTitle}>
            Build Your Humanoid Robot Step by Step
          </Heading>
          <p className={styles.sectionSubtitle}>
            Four comprehensive modules that take you from foundational concepts to a complete voice-controlled humanoid robot
          </p>
        </div>

        <div className={styles.modulesGrid}>
          <ModuleCard
            icon="📍"
            title="ROS 2 Foundations"
            description="Learn the core concepts of Robot Operating System 2, including nodes, topics, services, and actions that form the backbone of robotic communication."
            link="/docs/01-ros-2/intro-to-ros"
          />
          <ModuleCard
            icon="🏗️"
            title="Digital Twin & Simulation"
            description="Model your humanoid robot using URDF and simulate its behavior in Gazebo, including physics simulation and sensor data generation."
            link="/docs/02-digital-twin/urdf-modeling"
          />
          <ModuleCard
            icon="🚀"
            title="AI Brain with Isaac Sim"
            description="Deploy NVIDIA Isaac tools for perception and navigation, enabling your robot to understand and move within its environment."
            link="/docs/03-isaac-sim/intro-isaac-sim"
          />
          <ModuleCard
            icon="💬"
            title="Voice-Controlled VLA"
            description="Integrate Vision-Language-Action systems that allow you to command your robot with natural language and execute complex tasks."
            link="/docs/04-vla/whisper-integration"
          />
        </div>
      </div>
    </section>
  );
}

function HardwareSection() {
  return (
    <section className={styles.hardwareSection}>
      <div className="container">
        <div className={styles.hardwareContent}>
          <div className={styles.hardwareImage}>
            <div className={styles.hardwarePlaceholder}>Hardware Diagram</div>
          </div>
          <div className={styles.hardwareText}>
            <div className={styles.hardwareLabel}>Hardware Requirements</div>
            <Heading as="h2" className={styles.hardwareTitle}>
              Build Your Development Environment
            </Heading>
            <p className={styles.hardwareSubtitle}>
              Our recommended hardware setup for both simulation and potential real-world deployment.
            </p>
            <ul className={styles.hardwareList}>
              <li className={styles.hardwareItem}>
                <span className={styles.hardwareItemIcon}>💻</span>
                <div>
                  <strong>Workstation</strong>
                  <p>Ubuntu 22.04 LTS with 32GB+ RAM and NVIDIA GPU (RTX 3080 or better)</p>
                </div>
              </li>
              <li className={styles.hardwareItem}>
                <span className={styles.hardwareItemIcon}>🤖</span>
                <div>
                  <strong>Robot Platform</strong>
                  <p>Recommended humanoid platforms: Unitree H1, Tesla Optimus, or custom ROS-compatible platform</p>
                </div>
              </li>
              <li className={styles.hardwareItem}>
                <span className={styles.hardwareItemIcon}>🔧</span>
                <div>
                  <strong>Sensors</strong>
                  <p>RGB-D camera, IMU, force/torque sensors for proprioception and environment awareness</p>
                </div>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
}

function TechStackSection() {
  return (
    <section className={styles.techStackSection}>
      <div className="container">
        <div className={styles.sectionHeader}>
          <div className={styles.sectionLabel}>Technology Stack</div>
          <Heading as="h2" className={styles.sectionTitle}>
            Powered by Industry-Leading Tools
          </Heading>
          <p className={styles.sectionSubtitle}>
            Our curriculum leverages the most advanced tools in robotics and AI development.
          </p>
        </div>

        <div className={styles.techGrid}>
          <div className={styles.techItem}>
            <div className={styles.techIcon}>📍</div>
            <h3 className={styles.techTitle}>ROS 2 Humble</h3>
            <p className={styles.techDescription}>Robot Operating System 2 for robotic communication and control</p>
          </div>
          <div className={styles.techItem}>
            <div className={styles.techIcon}>🏗️</div>
            <h3 className={styles.techTitle}>Gazebo</h3>
            <p className={styles.techDescription}>Physics-based simulation environment for robot testing</p>
          </div>
          <div className={styles.techItem}>
            <div className={styles.techIcon}>🎮</div>
            <h3 className={styles.techTitle}>NVIDIA Isaac Sim</h3>
            <p className={styles.techDescription}>Photorealistic simulation and AI training platform</p>
          </div>
          <div className={styles.techItem}>
            <div className={styles.techIcon}>🧠</div>
            <h3 className={styles.techTitle}>OpenAI GPT</h3>
            <p className={styles.techDescription}>Large language models for task planning and reasoning</p>
          </div>
          <div className={styles.techItem}>
            <div className={styles.techIcon}>🎙️</div>
            <h3 className={styles.techTitle}>OpenAI Whisper</h3>
            <p className={styles.techDescription}>Speech recognition for voice command processing</p>
          </div>
          <div className={styles.techItem}>
            <div className={styles.techIcon}>🗺️</div>
            <h3 className={styles.techTitle}>Nav2</h3>
            <p className={styles.techDescription}>Navigation stack for autonomous robot movement</p>
          </div>
        </div>
      </div>
    </section>
  );
}

function WhyPhysicalAISection() {
  return (
    <section className={styles.whyPhysicalAISection}>
      <div className="container">
        <div className={styles.sectionHeader}>
          <div className={styles.sectionLabel}>The Future of AI</div>
          <Heading as="h2" className={styles.sectionTitle}>
            Why Physical AI & Embodied Intelligence?
          </Heading>
          <p className={styles.sectionSubtitle}>
            Understanding the paradigm shift from digital to physical intelligence.
          </p>
        </div>

        <div className={styles.whyGrid}>
          <div className={styles.whyItem}>
            <div className={styles.whyIcon}>🎯</div>
            <h3 className={styles.whyTitle}>Real-World Interaction</h3>
            <p className={styles.whyDescription}>
              Physical AI systems interact with the real world, learning from tangible experiences and sensory feedback.
            </p>
          </div>
          <div className={styles.whyItem}>
            <div className={styles.whyIcon}>🧠</div>
            <h3 className={styles.whyTitle}>Embodied Cognition</h3>
            <p className={styles.whyDescription}>
              Intelligence emerges from the interaction between the mind, body, and environment, not just abstract computation.
            </p>
          </div>
          <div className={styles.whyItem}>
            <div className={styles.whyIcon}>🔄</div>
            <h3 className={styles.whyTitle}>Continuous Learning</h3>
            <p className={styles.whyDescription}>
              Physical systems continuously adapt and learn from their environment, improving over time through interaction.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

function AIDrivenCTA() {
  return (
    <section className={styles.aiDrivenCTA}>
      <div className="container">
        <div className={styles.ctaContent}>
          <div className={styles.ctaIcon}>🚀</div>
          <div className={styles.ctaText}>
            <h2 className={styles.ctaTitle}>AI-Driven Development</h2>
            <p className={styles.ctaDescription}>
              This book teaches you to co-learn with AI agents using Spec-Driven Development.
              Write specifications that both humans and AI understand, and let intelligent systems
              generate significant code from your requirements.
            </p>
          </div>
          <Link
            className={clsx(
              "button button--primary button--lg",
              styles.ctaButtonLarge
            )}
            to="/docs/intro"
          >
            Start Your AI Journey
          </Link>
        </div>
      </div>
    </section>
  );
}

export default function Home(): ReactNode {
  const { siteConfig } = useDocusaurusContext();
  return (
    <Layout
      title="Physical AI & Humanoid Robotics"
      description="Learn to build complete humanoid robots with ROS 2, simulation, and AI - from digital intelligence to embodied intelligence"
    >
      <HomepageHeader />
      <ModulesSection />
      <HardwareSection />
      <TechStackSection />
      <WhyPhysicalAISection />
      <AIDrivenCTA />
    </Layout>
  );
}