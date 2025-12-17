import React, { useState } from 'react';
import clsx from 'clsx';
import styles from './InteractiveDiagram.module.css';

// Interactive Diagram Component for Physical AI & Humanoid Robotics textbook
const InteractiveDiagram = ({ title, description, elements, onElementClick }) => {
  const [activeElement, setActiveElement] = useState(null);
  const [hoveredElement, setHoveredElement] = useState(null);

  const handleElementClick = (element, index) => {
    setActiveElement(index);
    if (onElementClick) {
      onElementClick(element, index);
    }
  };

  return (
    <div className={styles.interactiveDiagramContainer}>
      <div className={styles.diagramHeader}>
        <h3 className={styles.diagramTitle}>{title}</h3>
        <p className={styles.diagramDescription}>{description}</p>
      </div>

      <div className={styles.diagramArea}>
        {elements.map((element, index) => (
          <div
            key={index}
            className={clsx(
              styles.diagramElement,
              {
                [styles.active]: activeElement === index,
                [styles.hovered]: hoveredElement === index,
              }
            )}
            onClick={() => handleElementClick(element, index)}
            onMouseEnter={() => setHoveredElement(index)}
            onMouseLeave={() => setHoveredElement(null)}
            style={element.style || {}}
          >
            <span className={styles.elementLabel}>{element.label}</span>
            {activeElement === index && (
              <div className={styles.elementInfo}>
                <h4>{element.title}</h4>
                <p>{element.description}</p>
                {element.details && <ul>
                  {element.details.map((detail, idx) => (
                    <li key={idx}>{detail}</li>
                  ))}
                </ul>}
              </div>
            )}
          </div>
        ))}
      </div>

      <div className={styles.legend}>
        <p>Click on diagram elements to learn more about them.</p>
      </div>
    </div>
  );
};

// Interactive Quiz Component
const InteractiveQuiz = ({ question, options, correctAnswer, explanation }) => {
  const [selectedOption, setSelectedOption] = useState(null);
  const [submitted, setSubmitted] = useState(false);
  const [feedback, setFeedback] = useState('');

  const handleSubmit = () => {
    if (selectedOption === correctAnswer) {
      setFeedback('Correct! Well done.');
    } else {
      setFeedback('Not quite. Try again or review the material.');
    }
    setSubmitted(true);
  };

  const handleReset = () => {
    setSelectedOption(null);
    setSubmitted(false);
    setFeedback('');
  };

  return (
    <div className={styles.quizContainer}>
      <div className={styles.quizQuestion}>
        <h4>{question}</h4>
      </div>

      <div className={styles.quizOptions}>
        {options.map((option, index) => (
          <div
            key={index}
            className={clsx(
              styles.quizOption,
              {
                [styles.selected]: selectedOption === index,
                [styles.correct]: submitted && index === correctAnswer,
                [styles.incorrect]: submitted && selectedOption === index && index !== correctAnswer,
              }
            )}
            onClick={() => !submitted && setSelectedOption(index)}
          >
            <span className={styles.optionText}>{option}</span>
          </div>
        ))}
      </div>

      <div className={styles.quizActions}>
        {!submitted ? (
          <button
            className={styles.submitButton}
            onClick={handleSubmit}
            disabled={selectedOption === null}
          >
            Submit Answer
          </button>
        ) : (
          <div className={styles.feedback}>
            <p className={styles.feedbackText}>{feedback}</p>
            <button className={styles.resetButton} onClick={handleReset}>
              Try Again
            </button>
            {explanation && submitted && selectedOption === correctAnswer && (
              <div className={styles.explanation}>
                <p>{explanation}</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

// Interactive Simulation Component
const InteractiveSimulation = ({ title, description, controls, onControlChange }) => {
  const [params, setParams] = useState({});

  const handleParamChange = (paramName, value) => {
    const newParams = { ...params, [paramName]: value };
    setParams(newParams);

    if (onControlChange) {
      onControlChange(newParams);
    }
  };

  return (
    <div className={styles.simulationContainer}>
      <div className={styles.simulationHeader}>
        <h3>{title}</h3>
        <p>{description}</p>
      </div>

      <div className={styles.simulationControls}>
        {controls.map((control, index) => (
          <div key={index} className={styles.controlGroup}>
            <label htmlFor={control.id} className={styles.controlLabel}>
              {control.label}:
            </label>
            {control.type === 'slider' ? (
              <div className={styles.sliderContainer}>
                <input
                  type="range"
                  id={control.id}
                  min={control.min}
                  max={control.max}
                  step={control.step}
                  value={params[control.id] || control.defaultValue}
                  onChange={(e) => handleParamChange(control.id, parseFloat(e.target.value))}
                  className={styles.slider}
                />
                <span className={styles.sliderValue}>
                  {params[control.id] || control.defaultValue} {control.unit}
                </span>
              </div>
            ) : control.type === 'select' ? (
              <select
                id={control.id}
                value={params[control.id] || control.defaultValue}
                onChange={(e) => handleParamChange(control.id, e.target.value)}
                className={styles.select}
              >
                {control.options.map((option, optIndex) => (
                  <option key={optIndex} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            ) : (
              <input
                type={control.type || 'text'}
                id={control.id}
                value={params[control.id] || control.defaultValue || ''}
                onChange={(e) => handleParamChange(control.id, e.target.value)}
                className={styles.input}
              />
            )}
          </div>
        ))}
      </div>

      <div className={styles.simulationVisualization}>
        <p>Simulation visualization would appear here based on the selected parameters.</p>
        <div className={styles.simulationOutput}>
          Current Parameters: {JSON.stringify(params, null, 2)}
        </div>
      </div>
    </div>
  );
};

export { InteractiveDiagram, InteractiveQuiz, InteractiveSimulation };