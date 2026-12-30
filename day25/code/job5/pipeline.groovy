pipeline {
    agent any

    // set the options on pipeline level
    options {
        timeout(time: 10, unit: 'MINUTES')
        timestamps()
    }

    stages {
        stage('Download') {
            steps {
                retry(3) {
                    sh 'curl http://testtesttest.com -o /tmp/file || exit 1'
                }
            }
        }
    }
}