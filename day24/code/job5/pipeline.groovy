pipeline {
    agent any

    // declare required environment variables
    environment {
        APP_NAME = "my application"
        ENV_NAME = "production"
    }

    // list of stages
    stages {
        stage('First Stage') {
            steps {
                echo "this is the first stage"
                echo "running build for application named: ${APP_NAME}"
                echo "running in environment named: ${ENV_NAME}"
            }
        }

        stage('Second Stage') {
            steps {
                echo "this is the second stage"
                echo "running build for application named: ${APP_NAME}"
                echo "running in environment named: ${ENV_NAME}"
            }
        }
    }

    // after the pipeline is executed
    post {
        always {echo "pipeline finished"}
        success {echo "pipeline successfully executed"}
        failure {echo "pipeline execution failed"}
    }
}