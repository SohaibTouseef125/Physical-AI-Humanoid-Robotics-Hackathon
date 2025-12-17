# Research: Docusaurus Frontend MDX & Custom Component Rendering Fix

## Decision: MDX Error Identification and Fixing Approach
**Rationale**: Need to systematically identify and fix MDX compilation errors to resolve "Could not parse expression with acorn" errors. This approach ensures we fix the root cause rather than just symptoms.
**Alternatives considered**:
- Complete rewrite of MDX files (discarded due to content preservation requirement)
- Ignore errors and work around them (discarded due to fundamental blocking issue)

## Decision: Safe MDX Syntax Patterns
**Rationale**: Establishing safe patterns prevents future MDX compilation errors and provides guidelines for content creators. This follows Docusaurus v2 best practices.
**Alternatives considered**:
- Allowing arbitrary JavaScript in MDX (discarded due to security and compilation issues)
- Restricting all JS expressions (discarded due to need for interactive components)

## Decision: Custom Component Integration Method
**Rationale**: Using proper Docusaurus v2 component integration methods ensures compatibility and prevents rendering issues. This aligns with how Docusaurus handles React components.
**Alternatives considered**:
- Standard React component imports in MDX (already being used but with errors)
- Creating a separate React app overlay (discarded due to complexity and Docusaurus conflicts)

## Decision: Docusaurus Entry Points Understanding
**Rationale**: Understanding why App.js/index.js are ignored in Docusaurus is critical for proper component integration. Docusaurus has its own entry point system that must be followed.
**Alternatives considered**:
- Forcing App.js usage (not possible with Docusaurus architecture)
- Ignoring entry point differences (would cause integration failures)

## Key Findings:

1. **MDX Compilation Issues**: Common causes of "Could not parse expression with acorn" errors:
   - Unescaped JSX inside code blocks
   - Improperly formatted JSX expressions (missing brackets, etc.)
   - JavaScript expressions that acorn cannot parse
   - Malformed MDX syntax (unbalanced tags, etc.)

2. **Docusaurus Component Integration**:
   - Custom components should be placed in `src/components/` directory
   - Components can be imported and used directly in MDX files
   - Components can be added to theme for global availability
   - Docusaurus uses its own App.js and layout system, not user's App.js

3. **Safe MDX Patterns**:
   - Use `{'{}'}` to display curly braces literally
   - Escape JSX in code blocks properly
   - Use proper import/export syntax for components in MDX
   - Follow MDX v1 specification for expressions

4. **Entry Point Clarification**:
   - Docusaurus has its own App.js and entry points
   - Custom App.js/index.js in project root are ignored
   - Docusaurus uses `docusaurus.config.js` and its own component hierarchy
   - Custom layouts can be added through theme configuration

## Implementation Approach:

1. **Phase 0**: Research and identification of all MDX files with errors
2. **Phase 1**: Fix MDX syntax issues systematically
3. **Phase 2**: Set up proper custom component integration
4. **Phase 3**: Verify and validate fixes