pipeline {
    agent any
    stages {
        stage('First Stage') {
            steps {
                echo "this is the first stage"
            }
        }

        stage("Parallel tasks") {
            // force the stage to fail if one of the parallel stages fails
            failFast true

            parallel {
                stage('task 1') {
                    steps {
                        sh 'sleep 10'
                        echo "task1 completed"
                    }
                }

                stage('task 2') {
                    steps {
                        sh 'sleep 15'
                        echo "task2 completed"
                    }
                }

                stage('task 3') {
                    steps {
                        sh 'sleep 20'
                        echo "task3 completed"
                    }
                }
            }
        }
    }
}