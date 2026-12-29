pipeline {
    agent any

    stages {
        stage('SCM') {
            steps {
                echo "downloading code from Github repo"
            }
        }

        stage('Run the app') {
            steps {
                echo "Running the application"
                sh "python3 /tmp/code/app.py"
            }
        }

        stage('Create Package') {
            steps {
                echo "Creating a package"
                sh "tar -cvf app.tar /tmp/code/*.py"
            }
        }
    }
}