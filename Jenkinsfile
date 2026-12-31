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
  }
  post { always { sh 'docker logout || true' } }
}
