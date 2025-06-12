import torch


def prepare_tensors(X_train, X_test, y_train, y_test):
    X_train_tensor = torch.FloatTensor(X_train)
    X_test_tensor = torch.FloatTensor(X_test)
    y_train_tensor = torch.FloatTensor(y_train.values)
    y_test_tensor = torch.FloatTensor(y_test.values)

    return X_train_tensor, X_test_tensor, y_train_tensor, y_test_tensor