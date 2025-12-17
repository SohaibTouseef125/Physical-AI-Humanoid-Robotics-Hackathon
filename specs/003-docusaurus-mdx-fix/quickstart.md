# Quickstart: Docusaurus Frontend MDX & Custom Component Rendering Fix

## Prerequisites
- Node.js 18+ installed
- npm or yarn package manager
- Git for version control
- Basic knowledge of MDX and React

## Setup and Installation

1. **Clone and navigate to the project**:
   ```bash
   git clone <repository-url>
   cd <project-directory>
   cd physical-ai-book
   ```

2. **Install dependencies**:
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Start the Docusaurus development server**:
   ```bash
   npm run start
   # or
   yarn start
   ```

## Identifying MDX Issues

1. **Check for compilation errors**:
   - Look for "Could not parse expression with acorn" errors in the console
   - Note which MDX files are causing the errors

2. **Common MDX syntax issues to look for**:
   - Unescaped JSX in code blocks: `{<Component />}`
   - Improperly formatted JavaScript expressions
   - Malformed MDX tags or unbalanced elements
   - Incorrect import/export syntax

## Fixing MDX Compilation Errors

1. **For unescaped JSX in code blocks**:
   ```md
   {/* Instead of this: */}
   `{<MyComponent />}`

   {/* Use this: */}
   `{'{<MyComponent />}'}`
   ```

2. **For JavaScript expressions**:
   ```md
   {/* Ensure proper formatting */}
   {variable && <Component prop={variable} />}
   ```

3. **For import statements in MDX files**:
   ```md
   import MyComponent from '@site/src/components/MyComponent';
   ```

## Adding Custom Components

1. **Create component in the right location**:
   ```bash
   # Create component file
   mkdir -p src/components
   touch src/components/MyComponent.js
   ```

2. **Component structure example**:
   ```jsx
   import React from 'react';

   const MyComponent = () => {
     return (
       <div className="my-component">
         <h3>Custom Component</h3>
       </div>
     );
   };

   export default MyComponent;
   ```

3. **Using the component in MDX**:
   ```md
   import MyComponent from '@site/src/components/MyComponent';

   # My Page

   Here's my custom component:

   <MyComponent />
   ```

## Verification Steps

1. **After making changes, verify no MDX errors**:
   ```bash
   npm run build
   # or
   yarn build
   ```

2. **Check the development server**:
   ```bash
   npm run start
   # or
   yarn start
   ```

3. **Confirm custom components render properly** in the browser.

## Safe MDX Patterns

- Use `{'{}'}` to display curly braces literally
- Always properly close JSX tags in MDX
- Use valid JavaScript expressions within `{}` in MDX
- Import components before using them in MDX files
- Follow Docusaurus v2 best practices for component integration

## Troubleshooting

- If you see "Could not parse expression with acorn" errors, check the specific file mentioned in the error
- If custom components don't render, ensure they're properly imported in the MDX file
- If the site doesn't update after changes, try restarting the development server