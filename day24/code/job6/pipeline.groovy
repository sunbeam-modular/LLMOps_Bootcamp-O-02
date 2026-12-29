pipeline {
    agent any

    stages {
        stage('Stage1') {
            steps {
                echo "this is stage1"

                // read value of credential of a type: "secret text"
                withCredentials([string(credentialsId: 'secret_key', variable: 'SECRET_KEY')]) {
                    echo "the secret value is: ${SECRET_KEY}"
                }
            }
        }
    }
}