pipeline {
    agent any

    stages {
        stage('SCM') {
            steps {
                echo "downloading code from Github repo"
            }
        }

        stage('Install Pytest') {
            steps {
                echo "Installing pytest"
                sh "pip install pytest --break-system-packages"
            }
        }

        stage('Test the app') {
            steps {
                echo "Testing the application"
                sh "pytest /tmp/code/app_test.py"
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