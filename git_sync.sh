#!/bin/bash
###############################################################################
# Git-based sync script: Clone/Pull code from Raspberry Pi Git repository
# This replaces rsync with native Git for version control
###############################################################################

# Configuration
# Pass Raspberry Pi SSH host or IP as first argument (see GIT_SYNC.md).
# Default assumes common hostname on local network; override e.g. ./git_sync.sh 192.168.1.5
RPI_HOST="${1:-raspberrypi}"
LOCAL_IMPL_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/4_implementation"
RPI_GIT_REPO=""  # set after SSH check: /home/<remote-user>/Project_ePaper_Co2_moniter

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

###############################################################################
# Helper functions
###############################################################################

log_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

log_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

log_error() {
    echo -e "${RED}✗ $1${NC}"
}

log_warn() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

###############################################################################
# Main sync logic
###############################################################################

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}ePaper CO2 Monitor - Git Sync${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check SSH connection
log_info "Testing SSH connection to ${RPI_HOST}..."
if ! ssh -o ConnectTimeout=5 "${RPI_HOST}" "exit" 2>/dev/null; then
    log_error "Cannot connect to ${RPI_HOST}"
    echo ""
    echo "Troubleshooting:"
    echo "  1. Check ~/.ssh/config for your Raspberry Pi host alias"
    echo "  2. Verify Raspberry Pi is running and network is accessible"
    echo "  3. Try: ssh ${RPI_HOST} 'exit'"
    echo ""
    echo "Or specify hostname/IP directly:"
    echo "  $0 192.168.x.x"
    exit 1
fi
log_success "SSH connection OK"
echo ""

RPI_USER=$(ssh "${RPI_HOST}" 'whoami')
if [ -z "${RPI_USER}" ]; then
    log_error "Could not get remote username (whoami)"
    exit 1
fi
RPI_GIT_REPO="/home/${RPI_USER}/Project_ePaper_Co2_moniter"

# Check if remote Git repo exists
log_info "Checking remote Git repository..."
if ! ssh "${RPI_HOST}" "test -d ${RPI_GIT_REPO}/.git" 2>/dev/null; then
    log_error "Git repository not found at ${RPI_HOST}:${RPI_GIT_REPO}"
    exit 1
fi
log_success "Remote repository found"
echo ""

# Clone or Pull
if [ ! -d "${LOCAL_IMPL_PATH}" ]; then
    # First time: Clone the repository
    log_info "First sync: Cloning repository..."

    git clone "${RPI_HOST}:${RPI_GIT_REPO}" "${LOCAL_IMPL_PATH}" 2>&1 | grep -v "Cloning into\|Receiving\|Resolving\|Unpacking\|done"

    if [ ${PIPESTATUS[0]} -eq 0 ]; then
        log_success "Repository cloned"
        echo ""
        echo "Next steps:"
        echo "  1. Review code in: ${LOCAL_IMPL_PATH}"
        echo "  2. Compare with design: ../3_detailed_design/"
        echo "  3. Document review in: ../reviews/"
    else
        log_error "Clone failed"
        exit 1
    fi
else
    # Subsequent syncs: Pull updates
    log_info "Updating from remote..."

    cd "${LOCAL_IMPL_PATH}"

    # Check for uncommitted changes
    if ! git diff-index --quiet HEAD --; then
        log_warn "Local changes detected (not pulling)"
        echo ""
        echo "Local modifications:"
        git status --short
        echo ""
        echo "To sync anyway, commit or stash local changes first:"
        echo "  cd 4_implementation/"
        echo "  git stash"
        exit 1
    fi

    # Pull from remote
    git pull origin master 2>&1 | head -20

    if [ $? -eq 0 ]; then
        log_success "Repository updated"
    else
        log_error "Pull failed"
        exit 1
    fi
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Sync Complete${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Last sync: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Implementation folder: ${LOCAL_IMPL_PATH}"
