pipeline {
    agent any
    stages {
        stage('scm') {
            steps {
                echo "downloading the code from GitHub Repo"
            }
        }

        stage('testing') {
            steps {
                echo 'unit testing the application'
            }
        }

        stage('approval') {
            // no agent is required
            agent none

            steps {
                // wait for 1 minute to get input from user
                timeout(time: 1, unit: 'MINUTES') {
                    // get the input from user
                    input(
                        message: 'Deploy the application to production',
                        ok: 'deploy'
                    )
                }
            }
        }

        stage('deploy') {
            steps {
                echo "application is deployed to the production"
            }
        }
    }
}