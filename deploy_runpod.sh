#!/bin/bash

# RunPod Serverless Deployment Script for WAN 2.2 Image to Video App
# This script helps prepare and deploy the application to RunPod

set -e

echo "🚀 WAN 2.2 Image to Video - RunPod Deployment Script"
echo "======================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required files exist
check_files() {
    print_status "Checking required files..."
    
    required_files=("main.py" "requirements.txt" "Dockerfile" "runpod.yaml")
    missing_files=()
    
    for file in "${required_files[@]}"; do
        if [[ ! -f "$file" ]]; then
            missing_files+=("$file")
        fi
    done
    
    if [[ ${#missing_files[@]} -gt 0 ]]; then
        print_error "Missing required files: ${missing_files[*]}"
        exit 1
    fi
    
    print_success "All required files found!"
}

# Check if git is initialized and has remote
check_git() {
    print_status "Checking git repository status..."
    
    if [[ ! -d ".git" ]]; then
        print_warning "Git repository not initialized. Initializing..."
        git init
    fi
    
    if ! git remote -v | grep -q origin; then
        print_warning "No remote origin found. Please add your GitHub/GitLab remote:"
        echo "git remote add origin <your-repo-url>"
        echo "git push -u origin main"
    else
        print_success "Git remote found!"
    fi
}

# Build and test Docker image locally
test_docker() {
    print_status "Testing Docker build locally..."
    
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    print_status "Building Docker image..."
    docker build -t wan-2.2-image-to-video:test .
    
    if [[ $? -eq 0 ]]; then
        print_success "Docker build successful!"
        
        # Test the container
        print_status "Testing container..."
        docker run --rm -d --name wan-test -p 8000:8000 wan-2.2-image-to-video:test
        
        # Wait for container to start
        sleep 10
        
        # Test health endpoint
        if curl -s http://localhost:8000/health > /dev/null; then
            print_success "Container test successful!"
        else
            print_warning "Container health check failed, but build was successful"
        fi
        
        # Cleanup
        docker stop wan-test
        docker rmi wan-2.2-image-to-video:test
    else
        print_error "Docker build failed!"
        exit 1
    fi
}

# Show deployment instructions
show_deployment_steps() {
    echo ""
    echo "📋 RunPod Deployment Steps"
    echo "=========================="
    echo ""
    echo "1. Push your code to GitHub/GitLab:"
    echo "   git add ."
    echo "   git commit -m 'Initial WAN 2.2 Image to Video app'"
    echo "   git push origin main"
    echo ""
    echo "2. Go to RunPod Console:"
    echo "   https://www.runpod.io/console/serverless"
    echo ""
    echo "3. Create New Endpoint:"
    echo "   - Click 'New Endpoint'"
    echo "   - Select 'Git Repository'"
    echo "   - Connect your GitHub/GitLab account"
    echo "   - Select this repository"
    echo ""
    echo "4. Configure Endpoint:"
    echo "   - Name: wan-2.2-image-to-video"
    echo "   - GPU: RTX 4090 (recommended) or RTX 3090"
    echo "   - Memory: 24GB+"
    echo "   - Storage: 50GB+"
    echo "   - Port: 8000"
    echo "   - Health Check: /health"
    echo ""
    echo "5. Deploy:"
    echo "   - Click 'Deploy Endpoint'"
    echo "   - Wait for build and deployment (5-10 minutes)"
    echo "   - Note the endpoint URL"
    echo ""
    echo "6. Test Deployment:"
    echo "   curl https://your-endpoint-url.runpod.net/health"
    echo ""
}

# Show configuration options
show_configuration() {
    echo ""
    echo "⚙️  Configuration Options"
    echo "========================"
    echo ""
    echo "GPU Types (recommended order):"
    echo "  - RTX 4090: Best performance, 24GB VRAM"
    echo "  - RTX 3090: Good performance, 24GB VRAM"
    echo "  - RTX 3080: Minimum viable, 10GB VRAM"
    echo "  - A100: Enterprise grade, 40GB+ VRAM"
    echo ""
    echo "Memory Requirements:"
    echo "  - Minimum: 16GB"
    echo "  - Recommended: 24GB+"
    echo "  - Optimal: 32GB+"
    echo ""
    echo "Storage Requirements:"
    echo "  - Model cache: ~10GB"
    echo "  - Temporary files: ~5GB"
    echo "  - Recommended: 50GB+"
    echo ""
}

# Main execution
main() {
    echo ""
    
    # Check files
    check_files
    
    # Check git
    check_git
    
    # Test Docker (optional)
    read -p "Do you want to test Docker build locally? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        test_docker
    fi
    
    # Show deployment information
    show_deployment_steps
    show_configuration
    
    echo ""
    print_success "Deployment script completed!"
    echo ""
    echo "Next steps:"
    echo "1. Push your code to GitHub/GitLab"
    echo "2. Follow the RunPod deployment steps above"
    echo "3. Test your endpoint once deployed"
    echo ""
    echo "For more information, see the README.md file"
}

# Run main function
main "$@"
