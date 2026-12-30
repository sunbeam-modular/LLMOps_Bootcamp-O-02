pipeline {
    agent any
    stages {
        stage('start python server') {
            steps {
                // start http server using python
                sh 'nohup python3 -m http.server 8000 > /tmp/http_server.logs 2>&1 &'
            }
        }

        stage('wait till the server comes online') {
            steps {
                timeout(time: 1, unit: 'MINUTES') {
                    // wait till the server comes online
                    waitUntil {
                        script {
                            sh(returnStatus: true, script: 'curl -fs http://localhost:8000/') == 0
                        }
                    }
                }
            }
        }

        stage('stop the server') {
            steps {
                sh 'pkill -f "http.server 8000"'
            }

            // applied on the stage level
            post {
                always { echo 'always for stage2' }
                success { echo 'success for stage2' }
                failure { echo 'failure for stage2' }
            }
        }
    }

    // applied at the pipeline level
    post {
        always { echo 'always block executed' }
        failure { echo 'failure block executed' }
        success { echo 'success block executed' }
        fixed { echo 'fixed block executed' }
        cleanup { echo 'cleanup block executed' }
    }
}