pipeline {
    agent any

    stages {
        
        stage('Install Pytest') {
            steps {
                echo "Installing pytest"
                sh "pip install pytest --break-system-packages"
            }
        }

        stage('Test the app') {
            steps {
                echo "Testing the application"
                sh "pytest"
            }
        }

        stage('Run the app') {
            steps {
                echo "Running the application"
                sh "python3 app.py"
            }
        }

        stage('Create Package') {
            steps {
                echo "Creating a package"
                sh "tar -cvf app.tar *.py"
            }
        }
    }
}