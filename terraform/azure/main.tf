terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}
provider "azurerm" {
  features {}
}
variable "location" {
  type    = string
  default = "centralindia"
}
variable "storage_name" { type = string }
resource "azurerm_resource_group" "app" {
  name     = "cloudcode-ai-lab"
  location = var.location
}
resource "azurerm_storage_account" "app" {
  name                            = var.storage_name
  resource_group_name             = azurerm_resource_group.app.name
  location                        = azurerm_resource_group.app.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
}
resource "azurerm_storage_container" "code" {
  name                  = "code-output"
  storage_account_id    = azurerm_storage_account.app.id
  container_access_type = "private"
}
