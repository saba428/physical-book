import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import styles from './index.module.css';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <h1 className="hero__title">{siteConfig.title}</h1>
        <p className="hero__subtitle">{siteConfig.tagline}</p>
        <div className={styles.buttons}>
          <Link
            className="button button--secondary button--lg"
            to="/docs/intro">
            Start Learning
          </Link>
        </div>
      </div>
    </header>
  );
}

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={`Welcome to ${siteConfig.title}`}
      description="Learn how to connect AI Agents to Humanoid Robots using ROS 2">
      <HomepageHeader />
      <main>
        <section className={styles.features}>
          <div className="container">
            <div className="row">
              <div className={clsx('col col--3')}>
                <div className="text--center padding-horiz--md padding-vert--lg">
                  <h3>Module 1: ROS 2</h3>
                  <p>Learn the robotic nervous system - nodes, topics, services, and Python agents with rclpy.</p>
                </div>
              </div>
              <div className={clsx('col col--3')}>
                <div className="text--center padding-horiz--md padding-vert--lg">
                  <h3>Module 2: Digital Twin</h3>
                  <p>Build simulations with Gazebo and Unity. Simulate sensors like LiDAR, cameras, and IMUs.</p>
                </div>
              </div>
              <div className={clsx('col col--3')}>
                <div className="text--center padding-horiz--md padding-vert--lg">
                  <h3>Module 3: NVIDIA Isaac</h3>
                  <p>Advanced AI-robot brain with Isaac Sim, Visual SLAM, and Nav2 path planning.</p>
                </div>
              </div>
              <div className={clsx('col col--3')}>
                <div className="text--center padding-horiz--md padding-vert--lg">
                  <h3>Module 4: VLA</h3>
                  <p>Vision-Language-Action with voice commands, LLM planning, and capstone project.</p>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>
    </Layout>
  );
}
