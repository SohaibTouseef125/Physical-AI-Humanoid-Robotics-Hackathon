# Physical AI & Humanoid Robotics Homepage Redesign Specification

## Project Overview
Redesign the homepage of the Physical AI & Humanoid Robotics Docusaurus book using the Circuit Copper (light mode) and Deep Space Terminal (dark mode) themes. The new design will feature a modern, robotics-focused layout with four core modules, hardware requirements, tech stack, and AI-driven development CTA.

## Functional Requirements

### 1. Hero Section (No Overflow)
- **Layout**: Full viewport width with centered content grid (image left, text right on desktop)
- **Content**:
  - Main title: "Physical AI & Humanoid Robotics"
  - Subtitle: "AI-Driven Development for Autonomous Systems"
  - Description: Brief overview of the book's focus
  - "Start Learning" button linking to `/docs/preface`
- **Styling**: No content overflow, clean typography with proper spacing

### 2. Four Module Cards
Create a responsive grid of four cards representing core book modules:
- **Robotic Nervous System**
- **Digital Twin**
- **AI Brain**
- **Vision-Language-Action**

Each card should include:
- Icon or visual representation
- Module title
- Brief description
- Hover effects with subtle animations

### 3. Hardware Requirements Section
- **Title**: "Hardware Requirements"
- **Content**: List of required hardware components and specifications
- **Layout**: Responsive grid or list format with clear hierarchy
- **Icons**: Visual indicators for each hardware component

### 4. Tech Stack Section
Organize into four categories with visual icons:
- **Middleware**: Communication and coordination frameworks
- **Simulation**: Physics engines and environment simulators
- **AI/ML**: Machine learning and AI frameworks
- **Hardware**: Physical computing and sensor platforms

### 5. Why Physical AI Section
- **Title**: "Why Physical AI?"
- **Content**: Key benefits and differentiators of Physical AI approach
- **Layout**: Feature list with icons and descriptions

### 6. AI-Driven Development CTA Block
- **Title**: "Ready to Build with AI-Driven Development?"
- **Content**: Call-to-action encouraging users to start learning
- **Button**: "Start Learning" linking to `/docs/preface`

## Theming Requirements

### Light Mode (Circuit Copper Palette)
- **Primary Copper Colors**:
  - `#B87333` (Primary copper)
  - `#8B5A2B` (Dark copper accent)
  - `#D4973B` (Light copper highlight)
- **Usage**:
  - All headings and titles in light mode
  - Accent elements and hover states
  - Border highlights and active states
- **No blue headings allowed** in light mode

### Dark Mode (Deep Space Terminal Palette)
- **Primary Cyan Colors**:
  - `#00E5FF` (Bright cyan)
  - `#4FF3FF` (Light cyan)
  - `#00BCD4` (Medium cyan)
  - `#B388FF` (Purple accent)
- **Usage**:
  - Replace all greens with cyan palette
  - Headings and titles in dark mode
  - Accent elements and interactive states
- **Green Removal**: Eliminate all green tones from dark mode

### Consistent Palette Application
Apply color schemes consistently across all CSS files:
- `custom.css`
- `doc-pages.css`
- `sidebar.css`
- `index.module.css`

## File Changes

### 1. `book-source/src/pages/index.tsx` - Complete Rewrite
- Replace current implementation with new component structure
- Implement hero section with responsive grid layout
- Create module cards with hover effects
- Add hardware requirements and tech stack sections
- Include Why Physical AI section and CTA block
- Ensure proper TypeScript typing and Docusaurus integration

### 2. `book-source/src/pages/index.module.css` - Complete Rewrite
- Create new CSS module with Circuit Copper/Deep Space Terminal themes
- Implement responsive grid layouts for all sections
- Add hover animations and transitions
- Ensure no overflow in hero section
- Apply consistent color palettes for both light/dark modes

### 3. `book-source/src/css/custom.css` - Palette Update Only
- Update global CSS variables for color themes
- Ensure consistent application of copper/cyan palettes
- Maintain existing functionality while updating colors

### 4. `book-source/src/css/doc-pages.css` - Palette Update Only
- Update color variables to match new themes
- Ensure consistency with main page design
- Maintain existing typography and layout features

### 5. `book-source/src/css/sidebar.css` - Palette Update Only
- Update sidebar colors to match Circuit Copper/Deep Space Terminal themes
- Apply copper palette in light mode, cyan palette in dark mode
- Maintain existing sidebar functionality and structure

## Acceptance Criteria

### Visual Requirements
- [ ] Homepage renders correctly in desktop and mobile views
- [ ] No color clashes (all greens removed from dark mode)
- [ ] No overflow in hero section or any other section
- [ ] All headings correctly styled according to light/dark mode palettes
- [ ] Visual pass in both color modes with consistent styling

### Technical Requirements
- [ ] Responsive design works on all screen sizes (desktop, tablet, mobile)
- [ ] All interactive elements have proper hover and focus states
- [ ] "Start Learning" button correctly links to `/docs/preface`
- [ ] All four module cards display with proper content and styling
- [ ] Hardware requirements section displays clearly
- [ ] Tech stack section organized in four clear categories
- [ ] Why Physical AI section presents key benefits effectively
- [ ] CTA block is prominent and actionable

### Performance Requirements
- [ ] Page loads quickly without performance issues
- [ ] Smooth animations and transitions (no jank)
- [ ] Proper image optimization and loading
- [ ] Efficient CSS with minimal bloat

## Non-Functional Requirements

### Code Quality
- Clean, maintainable JSX and CSS following Docusaurus conventions
- Proper TypeScript typing throughout
- No external libraries beyond Docusaurus defaults
- Semantic HTML structure for accessibility

### Accessibility
- Proper heading hierarchy (h1, h2, h3, etc.)
- Sufficient color contrast ratios for readability
- Keyboard navigation support
- Screen reader compatibility
- Focus management for interactive elements

### Browser Compatibility
- Support for modern browsers (Chrome, Firefox, Safari, Edge)
- Responsive behavior across all viewport sizes
- Consistent appearance across different devices

## Implementation Notes

### Component Structure
- Use Docusaurus Layout and Heading components
- Implement with TypeScript interfaces for props
- Use CSS Modules for local scoping
- Follow Docusaurus theme component patterns

### Responsive Design
- Mobile-first approach with progressive enhancement
- Flexible grid layouts using CSS Grid/Flexbox
- Appropriate spacing and typography scaling
- Touch-friendly interactive elements

### Performance Considerations
- Lazy loading for non-critical content
- Optimized images with proper formats
- Efficient CSS with minimal repaints/reflows
- Proper code splitting where applicable

This specification provides a comprehensive guide for implementing the redesigned homepage with the Circuit Copper and Deep Space Terminal themes, ensuring a cohesive and visually appealing experience for the Physical AI & Humanoid Robotics book.