# Quickstart: 001-ros2-fundamentals

## Setup Docusaurus Development Environment

### Prerequisites
- Node.js (version 18 or higher)
- npm or yarn package manager
- Git for version control
- A text editor or IDE

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd physical-book
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm start
   ```

4. **Open your browser**
   - Navigate to `http://localhost:3000`
   - You should see the Docusaurus site running

### Adding Content

1. **Create the docs directory if it doesn't exist**
   ```bash
   mkdir -p docs
   ```

2. **Create the three chapter files**:
   - `docs/ros2-fundamentals.md`
   - `docs/python-ros2-agents.md`
   - `docs/humanoid-urdf.md`

3. **Each chapter file should follow this format**:
   ```markdown
   ---
   id: chapter-id
   title: Chapter Title
   sidebar_label: Sidebar Title
   ---

   # Chapter Title

   Content goes here...
   ```

### Building for Production

1. **Build the static files**
   ```bash
   npm run build
   ```

2. **Serve the built files locally for testing**
   ```bash
   npm run serve
   ```

### Deploying to GitHub Pages

1. **Deploy to GitHub Pages**
   ```bash
   npm run deploy
   ```

2. **Configure GitHub Pages** in your repository settings to use the `gh-pages` branch

### Docusaurus Configuration

- Main configuration file: `docusaurus.config.js`
- Sidebar configuration: `sidebars.js`
- Additional styling: `src/css/custom.css`
- Custom components: `src/components/`

### Running Tests

- **Check for broken links**: `npm run build` will validate internal links
- **Check for build errors**: `npm run build` will catch syntax errors
- **Preview changes**: `npm start` provides live reload during development

### Development Workflow

1. Make changes to Markdown files
2. Save the files
3. View changes in the browser (auto-refresh)
4. Commit changes when satisfied
5. Push changes to repository