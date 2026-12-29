// sequence of stages
pipeline {

    // select required agent
    agent any

    // sequence of stages
    stages {

        // stage 1
        stage('First Stage') {

            // execute the command
            steps {
               echo "this is the first stage"
            }
        }

        stage('Second Stage') {
            steps {
                echo "this is the second stage"
            }
        }

    }
}