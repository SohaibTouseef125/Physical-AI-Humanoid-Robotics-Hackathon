# Data Model: Docusaurus Frontend MDX & Custom Component Rendering Fix

## Entity: MDX File
- **name**: string - filename with .mdx extension
- **path**: string - relative path from docs directory
- **content**: string - raw MDX content
- **errors**: array - list of compilation errors found
- **status**: enum - ['pending', 'fixed', 'verified']
- **validation_rules**:
  - Must have valid MDX syntax
  - Cannot contain unescaped JSX in code blocks
  - Must follow proper import/export patterns

## Entity: Custom Component
- **name**: string - component name
- **path**: string - relative path from src/components/
- **type**: enum - ['standalone', 'theme', 'page']
- **usage**: array - list of MDX files using this component
- **exports**: array - list of exported component names
- **validation_rules**:
  - Must have proper React component structure
  - Must be compatible with Docusaurus v2
  - Must export properly for MDX usage

## Entity: Docusaurus Configuration
- **config_file**: string - path to docusaurus.config.js
- **plugins**: array - list of active plugins
- **themes**: array - list of active themes
- **presets**: array - list of active presets
- **custom_fields**: object - custom configuration options
- **validation_rules**:
  - Must be valid JavaScript/JSON
  - Must follow Docusaurus v2 configuration schema
  - Plugin configurations must be valid

## Entity: Entry Point
- **type**: enum - ['layout', 'theme', 'page', 'component']
- **path**: string - path to the entry point file
- **usage_context**: enum - ['app', 'page', 'component', 'global']
- **dependencies**: array - list of required dependencies
- **validation_rules**:
  - Must align with Docusaurus entry point expectations
  - Should not conflict with default Docusaurus entry points

## Entity: Safe MDX Pattern
- **pattern_type**: enum - ['expression', 'jsx', 'import', 'export', 'escape']
- **syntax**: string - the correct syntax pattern
- **description**: string - explanation of the pattern
- **examples**: array - code examples of correct usage
- **anti_examples**: array - code examples of incorrect usage
- **validation_rules**:
  - Must be compliant with MDX v1 specification
  - Must not cause acorn parser errors
  - Must be documented for content creators