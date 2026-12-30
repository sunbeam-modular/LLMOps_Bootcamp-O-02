pipeline {
    agent any

    // define the list of parameters
    parameters {
        choice(name: 'ENV', choices:['dev', 'staging', 'prod'], description: 'Environment name')
        string(name: 'NOTE', defaultValue: '', description: 'Release notes')
    }

    stages {

        // mandate user to enter release notes
        stage('Validate') {
            steps {
                script {
                    if (params.NOTE.trim() == "") {
                        error "Release notes are mandatory"
                    } else {
                        echo "user has entered the release notes"
                    }
                }
            }
        }

        stage('Dev') {
            when { environment name: 'ENV', value: 'dev' }
            steps {
                echo "This is dev deployment block"
            }
        }

        stage('Staging') {
            when { environment name: 'ENV', value: 'staging' }
            steps {
                echo "This is staging deployment block"
            }
        }

        stage('Prod') {
            when { environment name: 'ENV', value: 'prod' }
            steps {
                echo "This is production deployment block"
            }
        }

        stage('Print Info') {
            steps {
                echo "environment selected: ${params.ENV}"
                echo "release notes: ${params.NOTE}"
            }
        }
    }
}