pipeline {
    agent any
    stages {
        stage('stage 1') {
            steps {
                echo "this is stage 1"
            }
        }

        stage('stage 2') {
            failFast true
            parallel {
                stage('writer') {
                    steps {
                        sh 'sleep 1'
                        sh 'echo "this is write stage" > /tmp/test_file.txt'
                        sh 'sleep 10'
                    }
                }

                stage('reader') {
                    steps {
                        sh 'cat /tmp/test_file.txt || echo "file is not yet created"'
                        sh 'sleep 2'
                        sh 'cat /tmp/test_file.txt || echo "file is not yet created"'
                    }
                }
            }
        }
    }
}