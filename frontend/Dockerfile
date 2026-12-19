# Vue Frontend
from node:26.8.1-alpine
workdir /app

copy . .

# `ci` install exactly the version found in package-lock.json
# where `install` the package in any version
run npm ci

# For information
expose 5173

# --host 0.0.0.0 is required to accept connection from outside the contener
cmd ["npm", "run", "dev", "--", "--host", "0.0.0.0"]