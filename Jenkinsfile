pipeline {
  agent any
  options {
    disableConcurrentBuilds()
    skipDefaultCheckout(true)
    timeout(time: 30, unit: 'MINUTES')
  }
  triggers { githubPush() }
  environment {
    IMAGE = 'isamzia11/taskflow'
    RG    = 'rg-taskflow'
    APP   = 'taskflow-isam-hooria'
    AZURE_CONFIG_DIR = "${WORKSPACE}/.azure"
  }
  stages {
    stage('Checkout') {
      steps {
        checkout scm
        script {
          def sha = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
          env.TAG = "jenkins-${env.BUILD_NUMBER}-${sha}"
        }
      }
    }
    stage('Install dependencies') {
      steps { sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt' }
    }
    stage('Build') {
      steps { sh '.venv/bin/python -m compileall -q app && .venv/bin/ruff check app tests' }
    }
    stage('Test') {
      steps { sh '.venv/bin/pytest --junitxml=reports/junit.xml' }
      post { always { junit 'reports/junit.xml' } }
    }
    stage('Docker build') {
      steps { sh 'docker build --platform linux/amd64 --build-arg APP_VERSION=$TAG -t $IMAGE:$TAG .' }
    }
    stage('Publish image') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub',
            usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          sh 'echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin'
          sh 'docker push $IMAGE:$TAG'
        }
      }
    }
    stage('Deploy to Azure') {
      steps {
        withCredentials([
            usernamePassword(credentialsId: 'azure-sp',
              usernameVariable: 'AZ_ID', passwordVariable: 'AZ_SECRET'),
            string(credentialsId: 'azure-tenant-id', variable: 'AZ_TENANT')]) {
          sh '''
            az login --service-principal -u "$AZ_ID" -p "$AZ_SECRET" -t "$AZ_TENANT" --output none
            az webapp config container set -g "$RG" -n "$APP" \
              --container-image-name "docker.io/$IMAGE:$TAG" --output none
            az webapp restart -g "$RG" -n "$APP"
            az webapp show -g "$RG" -n "$APP" --query defaultHostName -o tsv > host.txt
          '''
        }
      }
    }
    stage('Verify') {
      steps { sh 'bash scripts/verify.sh "https://$(cat host.txt)" "$TAG"' }
    }
  }
  post { always { sh 'docker logout || true; az logout || true; rm -rf .azure' } }
}
